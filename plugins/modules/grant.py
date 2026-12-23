#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: grant
short_description: Manage roles of users, groups and teams
version_added: "1.0.0"
description:
  - Gives a user or a group a role on something in Glodrik, changes it and takes it away.
  - It also shares what one team owns with another team.
  - It can take permissions away from a user or a group, even where they have a role further down.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the organization.
    type: str
    required: true
  scope_type:
    description:
      - What the role is on. It also applies to everything in there.
    type: str
    default: organization
    choices:
      - organization
      - team
      - folder
      - template
      - credential
      - gateway
      - inventory
      - project
      - execution_environment
      - namespace
  scope_name:
    description:
      - The name of the object, for anything but the organization. A folder or template with its path, such as
        V(Servers/Patching).
    type: str
  scope_team:
    description:
      - The name of the team that has the object. Needed for folders and templates; the others are found by their name
        alone without it.
    type: str
  user:
    description:
      - The username of who gets the role.
    type: str
  group:
    description:
      - The name of the group whose members get the role.
    type: str
  share_with:
    description:
      - The name of the team that may use the object, for what another team owns.
    type: str
  role:
    description:
      - The role. Needed with O(user) and O(group) unless O(state=absent).
      - V(removal) only takes away the permissions in O(removes) (needs Glodrik 0.2.3 or later).
      - A removal stays a removal and a role a role. To switch, remove it first.
    type: str
    choices:
      - viewer
      - use
      - operator
      - tester
      - editor
      - admin
      - removal
  removes:
    description:
      - The permissions taken away from the user or group, here and on everything in there (needs Glodrik 0.2.3 or
        later). They count even where the user or group has a role further down, but not for organization or team
        admins.
      - Without V(view) nothing is left.
      - Needed with O(role=removal). An empty list gives everything back; left out, what the grant takes away stays
        as it is.
    type: list
    elements: str
    choices:
      - view
      - use
      - run
      - test
      - edit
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
- name: The group may change everything of the team
  glodrik.platform.grant:
    organization: Platform
    scope_type: team
    scope_name: Linux
    group: Linux admins
    role: editor

- name: A user may launch one template
  glodrik.platform.grant:
    organization: Platform
    scope_type: template
    scope_team: Linux
    scope_name: Servers/Patching/Update servers
    user: carla
    role: operator

- name: Another team may use an inventory
  glodrik.platform.grant:
    organization: Platform
    scope_type: inventory
    scope_team: Linux
    scope_name: Linux servers
    share_with: Databases

- name: An operator of the team who may not run templates in one folder
  glodrik.platform.grant:
    organization: Platform
    scope_type: folder
    scope_team: Linux
    scope_name: Servers/Production
    user: carla
    role: removal
    removes:
      - run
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org = module.organization()
    if org is None:
        return None
    team = module.team(p["scope_team"], org)
    scope = module.scope(p["scope_type"], p["scope_name"], org, team)
    if scope is None:
        return None
    if p["share_with"]:
        key, who, role = "grantee_team_id", module.team(p["share_with"], org), "use"
    elif p["user"]:
        key, who, role = "username", p["user"].strip().lower(), p["role"]
    else:
        key, role = "group_id", p["role"]
        groups = [] if isinstance(org, Planned) else module.objects("user_group", organization=org)
        who = next((x["id"] for x in groups if p["group"] in (x["name"], x["id"])), None)
        if who is None and p["state"] == "present":
            who = module.missing("group", p["group"])
    found = []
    if not isinstance(scope, Planned):
        found = module.client.get("/grants", scope_type=p["scope_type"], scope_id=scope)
    existing = next((x for x in found if who is not None and x[key] == who), None)
    if p["state"] == "present" and role is None:
        module.fail("role is required")
    if existing is not None:
        existing["name"] = existing["username"] or existing["group_name"] or existing["grantee_team_name"]
    wanted = {"role": role}
    if p["removes"] is not None:
        wanted["removes"] = p["removes"]
    create = {"scope_type": p["scope_type"], "scope_id": scope, key: who}
    return module.ensure("grant", existing, wanted, create=create, path="/grants")


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "scope_type": {
                "type": "str",
                "default": "organization",
                "choices": [
                    "organization",
                    "team",
                    "folder",
                    "template",
                    "credential",
                    "gateway",
                    "inventory",
                    "project",
                    "execution_environment",
                    "namespace",
                ],
            },
            "scope_name": {"type": "str"},
            "scope_team": {"type": "str"},
            "user": {"type": "str"},
            "group": {"type": "str"},
            "share_with": {"type": "str"},
            "role": {"type": "str", "choices": ["viewer", "use", "operator", "tester", "editor", "admin", "removal"]},
            "removes": {"type": "list", "elements": "str", "choices": ["view", "use", "run", "test", "edit"]},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
        mutually_exclusive=[("user", "group", "share_with"), ("share_with", "removes")],
        required_one_of=[("user", "group", "share_with")],
        required_if=[("role", "removal", ("removes",))],
    )
    module.run(work)


if __name__ == "__main__":
    main()
