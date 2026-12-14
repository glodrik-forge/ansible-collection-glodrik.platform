#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: report_token
short_description: Manage reporting tokens
version_added: "1.0.0"
description:
  - Creates and revokes a team's reporting tokens. The callback plugin C(glodrik.report.report) reports playbook runs
    on other machines to Glodrik with them.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the team's organization.
    type: str
    required: true
  team:
    description:
      - The team's name.
    type: str
    required: true
  name:
    description:
      - The token's name.
    type: str
    required: true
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
- name: A token for the CI runners
  glodrik.platform.report_token:
    organization: Platform
    team: Linux
    name: CI runners
  register: glodrik_report_token
  no_log: true
"""

RETURN = r"""
id:
  description: The token's ID.
  returned: when it exists, or existed before it was removed
  type: str
object:
  description: The token as Glodrik's API returns it, without its value.
  returned: when O(state=present)
  type: dict
token:
  description: The token. Glodrik shows it only once, when it's made.
  returned: when the token is new
  type: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org, team = module.place()
    path = "/report-tokens"
    tokens = [] if isinstance(team, Planned) else module.client.get(path, organization=org)
    existing = next((x for x in tokens if x["team_id"] == team and x["name"] == p["name"]), None)
    result = module.ensure("report_token", existing, {}, create={"team_id": team, "name": p["name"]}, path=path)
    result["token"] = (result.get("object") or {}).pop("token", None)
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
