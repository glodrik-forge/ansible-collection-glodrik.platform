#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: object_info
short_description: Get information about objects
version_added: "1.0.0"
description:
  - Returns objects in Glodrik as its API returns them.
  - For anything else the API has, see P(glodrik.platform.api#lookup).
author:
  - René Koch (@scrat14)
options:
  kind:
    description:
      - The kind of object.
    type: str
    required: true
    choices:
      - credential
      - execution_environment
      - folder
      - gateway
      - inventory
      - namespace
      - notifier
      - organization
      - project
      - remote_source
      - schedule
      - team
      - template
      - user
      - user_group
      - worker
  organization:
    description:
      - Only those of this organization.
    type: str
  team:
    description:
      - Only those of this team. Needs O(organization).
    type: str
  name:
    description:
      - Only those of this name.
    type: str
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: All templates of a team
  glodrik.platform.object_info:
    kind: template
    organization: Platform
    team: Linux
  register: glodrik_templates
"""

RETURN = r"""
objects:
  description: The objects.
  returned: always
  type: list
  elements: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    org = module.organization() if p["organization"] else None
    team = module.team(p["team"], org) if p["team"] else None
    found = module.objects(p["kind"])
    if org and p["kind"] in ("folder", "template"):
        teams = {x["id"] for x in module.objects("team", organization=org)}
        found = [x for x in found if x["team_id"] in teams]
    elif org:
        found = [x for x in found if x.get("organization_id", x["id"]) == org]
    if team:
        found = [x for x in found if (x["id"] if p["kind"] == "team" else x.get("team_id")) == team]
    if p["name"]:
        found = [x for x in found if x.get("name") == p["name"] or x.get("username") == p["name"]]
    return {"objects": found}


def main():
    module = GlodrikModule(
        argument_spec={
            "kind": {
                "type": "str",
                "required": True,
                "choices": [
                    "credential",
                    "execution_environment",
                    "folder",
                    "gateway",
                    "inventory",
                    "namespace",
                    "notifier",
                    "organization",
                    "project",
                    "remote_source",
                    "schedule",
                    "team",
                    "template",
                    "user",
                    "user_group",
                    "worker",
                ],
            },
            "organization": {"type": "str"},
            "team": {"type": "str"},
            "name": {"type": "str"},
        },
        required_by={"team": "organization"},
    )
    module.run(work)


if __name__ == "__main__":
    main()
