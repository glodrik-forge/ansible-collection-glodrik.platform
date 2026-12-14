#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: job_wait
short_description: Wait for a job
version_added: "1.0.0"
description:
  - Waits until a job in Glodrik has finished.
author:
  - René Koch (@scrat14)
options:
  id:
    description:
      - The job's ID, such as M(glodrik.platform.job_launch) returns it.
    type: str
    required: true
  fail:
    description:
      - Whether the task fails if the job didn't succeed.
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
- name: Wait for at most an hour
  glodrik.platform.job_wait:
    id: "{{ glodrik_create.id }}"
    wait_timeout: 3600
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
hosts:
  description: The results of each host, as in the play recap.
  returned: when the job has finished
  type: list
  elements: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    job = module.client.get(f"/jobs/{p['id']}")
    job = module.wait_for_job(job, p["wait_timeout"], p["wait_interval"], p["fail"])
    hosts = module.client.get(f"/jobs/{job['id']}/hosts")
    return {"id": job["id"], "job": job, "url": module.job_url(job), "hosts": hosts}


def main():
    module = GlodrikModule(
        argument_spec={
            "id": {"type": "str", "required": True},
            "fail": {"type": "bool", "default": True},
            "wait_timeout": {"type": "int", "default": 0},
            "wait_interval": {"type": "int", "default": 2},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
