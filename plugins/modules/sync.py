#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: sync
short_description: Sync a project, an inventory source or a remote source
version_added: "1.0.0"
description:
  - Starts the sync of a project, an inventory source or a remote source of the Library in Glodrik, and waits for it.
  - If it's syncing already, the module waits for that sync.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of its organization.
    type: str
    required: true
  team:
    description:
      - The name of the team that owns it. Without it, it's found by its name alone.
    type: str
  project:
    description:
      - The project to sync.
    type: str
  inventory:
    description:
      - The inventory whose source to sync.
    type: str
  inventory_source:
    description:
      - The inventory source to sync. Needed with O(inventory).
    type: str
  remote_source:
    description:
      - The remote source of the Library to sync.
    type: str
  wait:
    description:
      - Whether to wait until the job has finished. The task then fails if the job didn't succeed.
    type: bool
    default: true
  wait_timeout:
    description:
      - How many seconds to wait. V(0) is no limit.
    type: int
    default: 0
  wait_interval:
    description:
      - How many seconds to wait between two looks at the job.
    type: int
    default: 2
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: Sync a project
  glodrik.platform.sync:
    organization: Platform
    project: Linux playbooks

- name: Sync an inventory source without waiting for it
  glodrik.platform.sync:
    organization: Platform
    inventory: Linux servers
    inventory_source: NetBox
    wait: false
"""

RETURN = r"""
id:
  description: The job's ID.
  returned: when there is a job
  type: str
job:
  description: The job as Glodrik's API returns it.
  returned: when there is a job
  type: dict
url:
  description: The job's page in Glodrik.
  returned: when there is a job
  type: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import KINDS
from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def target_of(module, org, team):
    """(path, object) of what to sync; (None, None) if check mode only plans it"""
    p = module.params
    for kind in ("project", "remote_source"):
        if p[kind]:
            id = module.container(kind, p[kind], org, team)
            if isinstance(id, Planned):
                return None, None
            path = f"{KINDS[kind][0]}/{id}"
            return path, module.client.get(path)
    inventory = module.container("inventory", p["inventory"], org, team)
    if isinstance(inventory, Planned):
        return None, None
    path = f"/inventories/{inventory}/sources"
    for x in module.objects("inventory_source", path):
        if x["name"] == p["inventory_source"]:
            return f"{path}/{x['id']}", x
    module.missing("inventory source", p["inventory_source"])
    return None, None


def work(module):
    p = module.params
    org, team = module.place()
    path, target = target_of(module, org, team)
    if module.check_mode:
        return {"changed": True}
    if target["sync_status"] in ("pending", "running") and target["sync_job_id"]:
        job = module.client.get(f"/jobs/{target['sync_job_id']}")
    else:
        job = module.client.post(f"{path}/sync")
    if p["wait"]:
        job = module.wait_for_job(job, p["wait_timeout"], p["wait_interval"])
    return {"changed": True, "id": job["id"], "job": job, "url": module.job_url(job)}


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "project": {"type": "str"},
            "inventory": {"type": "str"},
            "inventory_source": {"type": "str"},
            "remote_source": {"type": "str"},
            "wait": {"type": "bool", "default": True},
            "wait_timeout": {"type": "int", "default": 0},
            "wait_interval": {"type": "int", "default": 2},
        },
        mutually_exclusive=[("project", "inventory", "remote_source")],
        required_one_of=[("project", "inventory", "remote_source")],
        required_together=[("inventory", "inventory_source")],
    )
    module.run(work)


if __name__ == "__main__":
    main()
