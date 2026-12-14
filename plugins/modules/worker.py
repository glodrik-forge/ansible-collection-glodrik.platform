#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: worker
short_description: Manage workers
version_added: "1.0.0"
description:
  - Changes and removes workers. Needs a system admin.
  - Workers register themselves at Glodrik, so the module can't add one.
author:
  - René Koch (@scrat14)
options:
  name:
    description:
      - The worker's name.
    type: str
    required: true
  enabled:
    description:
      - Whether it takes new jobs.
    type: bool
  self_heal:
    description:
      - Whether it syncs its copies of projects again on its own after an error.
    type: bool
  self_heal_minutes:
    description:
      - >-
        For O(self_heal): after how many minutes.
    type: int
  parallel_jobs:
    description:
      - How many jobs it runs at the same time. V(0) lets Glodrik choose by its CPUs and memory.
    type: int
  library_jobs:
    description:
      - How many jobs of the Library it runs at the same time. V(0) lets Glodrik choose.
    type: int
  library_threads:
    description:
      - How many versions each job of the Library imports at the same time. V(0) lets Glodrik choose.
    type: int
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
- name: No new jobs during maintenance
  glodrik.platform.worker:
    name: worker2
    enabled: false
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
    existing = next((x for x in module.objects("worker") if x["name"] == p["name"]), None)
    if existing is None and p["state"] == "present":
        module.fail(f"worker {p['name']!r} not found")
    wanted = module.values("worker")[0]
    if p["enabled"] is not None and existing is not None:
        existing["enabled"] = existing["state"] != "disabled"
        wanted["enabled"] = p["enabled"]
        result = module.ensure("worker", existing, wanted)
        result["changed"] = any(existing[k] != v for k, v in wanted.items())
        return result
    return module.ensure("worker", existing, wanted)


def main():
    module = GlodrikModule(
        argument_spec={
            "name": {"type": "str", "required": True},
            "enabled": {"type": "bool"},
            "self_heal": {"type": "bool"},
            "self_heal_minutes": {"type": "int"},
            "parallel_jobs": {"type": "int"},
            "library_jobs": {"type": "int"},
            "library_threads": {"type": "int"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
