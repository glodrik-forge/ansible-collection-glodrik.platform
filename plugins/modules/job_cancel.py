#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: job_cancel
short_description: Cancel a job
version_added: "1.0.0"
description:
  - Cancels a job in Glodrik. Nothing happens if it has finished.
author:
  - René Koch (@scrat14)
options:
  id:
    description:
      - The job's ID, such as M(glodrik.platform.job_launch) returns it.
    type: str
    required: true
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: Cancel a job
  glodrik.platform.job_cancel:
    id: "{{ glodrik_create.id }}"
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import FINISHED, GlodrikModule


def work(module):
    job = module.client.get(f"/jobs/{module.params['id']}")
    changed = job["status"] not in FINISHED and not job["cancel_requested_at"]
    if changed and not module.check_mode:
        job = module.client.post(f"/jobs/{job['id']}/cancel")
    return {"changed": changed, "id": job["id"], "job": job, "url": module.job_url(job)}


def main():
    module = GlodrikModule(
        argument_spec={
            "id": {"type": "str", "required": True},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
