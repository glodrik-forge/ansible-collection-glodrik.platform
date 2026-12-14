#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: team
short_description: Manage teams
version_added: "1.0.0"
description:
  - Creates, changes and removes teams in Glodrik.
  - The options for defaults name credentials and execution environments, so they can only be set once these exist.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of its organization.
    type: str
    required: true
  name:
    description:
      - Its name.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used.
    type: str
  description:
    description:
      - A description.
    type: str
  default_credential:
    description:
      - The machine credential for hosts of its templates that get none from host, group or template. An empty text
        removes it.
    type: str
  default_vault_credentials:
    description:
      - Vault credentials for the team's jobs. They come before the organization's with the same vault ID.
    type: list
    elements: str
  default_execution_environment:
    description:
      - What its templates run in that have no execution environment of their own. An empty text removes it.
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
- name: Create a team
  glodrik.platform.team:
    organization: Platform
    name: Linux
    description: Runs the Linux servers

- name: Set the machine credential of the team's jobs
  glodrik.platform.team:
    organization: Platform
    name: Linux
    default_credential: Ansible SSH key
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

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import FIELDS
from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org = module.organization()
    if org is None:
        return None
    found = {} if isinstance(org, Planned) else {x["name"]: x for x in module.objects("team", organization=org)}
    target = p["new_name"] or p["name"]
    existing = found.get(p["name"]) or (found.get(target) if p["state"] == "present" else None)
    wanted = {}
    if p["state"] == "present":
        wanted = module.values("team")[0]
        if existing is not None and existing["name"] != target:
            wanted["name"] = target
        given = {k: v for k, v in p.items() if k in FIELDS["team_defaults"] and v is not None}
        if given and existing is None and not module.check_mode:
            # They may name objects of the team: it has to exist first.
            made = module.ensure("team", None, wanted, create={"organization_id": org, "name": target})
            module.forget()
            defaults = module.values("team_defaults", org, made["id"])[0]
            made["object"] = module.client.patch(f"/teams/{made['id']}", defaults)
            return made
        team = existing["id"] if existing else Planned(target)
        wanted.update(module.values("team_defaults", org, team)[0] if given else {})
    return module.ensure("team", existing, wanted, create={"organization_id": org, "name": target})


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "description": {"type": "str"},
            "default_credential": {"type": "str"},
            "default_vault_credentials": {"type": "list", "elements": "str"},
            "default_execution_environment": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
