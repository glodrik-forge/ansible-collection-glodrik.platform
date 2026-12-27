#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: zone
short_description: Manage worker zones
version_added: "1.2.0"
description:
  - Creates, changes and removes worker zones in Glodrik (needs Glodrik 0.3.0 or later and a system administrator).
  - A worker zone's workers, which set C(GLODRIK_WORKER_ZONE) to its name, run the jobs of the hosts set to it, such as
    hosts in a DMZ. Zones belong to the whole installation, not to an organization.
  - A zone can only be removed when no worker is in it and nothing is set to it.
author:
  - René Koch (@scrat14)
options:
  name:
    description:
      - Its name, as its workers' C(GLODRIK_WORKER_ZONE) has it.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used. Its workers must set the new name
        too.
    type: str
  description:
    description:
      - A description.
    type: str
  state:
    description:
      - Whether it should exist.
    type: str
    default: present
    choices:
      - present
      - absent
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: A zone for the DMZ's workers
  glodrik.platform.zone:
    name: dmz
    description: Web servers in the DMZ

- name: Run the DMZ hosts' jobs there
  glodrik.platform.inventory_group:
    organization: Platform
    inventory: Linux servers
    name: dmz
    zone: dmz
"""

RETURN = r"""
id:
  description: The ID.
  returned: when it exists, or existed before it was removed
  type: str
object:
  description: It as Glodrik's API returns it. In check mode, as it would be.
  returned: when O(state=present)
  type: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    found = {x["name"]: x for x in module.objects("zone")}
    target = p["new_name"] or p["name"]
    existing = found.get(p["name"]) or (found.get(target) if p["state"] == "present" else None)
    wanted = module.values("zone")[0] if p["state"] == "present" else {}
    if existing is not None and existing["name"] != target:
        wanted["name"] = target
    return module.ensure("zone", existing, wanted, create={"name": target})


def main():
    module = GlodrikModule(
        argument_spec={
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "description": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
