#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: user_group
short_description: Manage groups of users
version_added: "1.0.0"
description:
  - Creates, changes and removes groups of users in an organization, with their members.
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
  directory_groups:
    description:
      - Groups of the single sign-on provider. Their members are in this group from their next sign-in on.
    type: list
    elements: str
  members:
    description:
      - The usernames of its members. Members that single sign-on put there aren't touched.
    type: list
    elements: str
  append:
    description:
      - V(true) adds O(members) and keeps the others.
    type: bool
    default: false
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
- name: Create a group with two members
  glodrik.platform.user_group:
    organization: Platform
    name: Linux admins
    members:
      - anna
      - ben

- name: Fill a group from the single sign-on provider
  glodrik.platform.user_group:
    organization: Platform
    name: Operators
    directory_groups:
      - glodrik-operators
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
members:
  description: The usernames of its members.
  returned: when O(members) is set
  type: list
  elements: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org = module.organization()
    if org is None:
        return None
    found = {} if isinstance(org, Planned) else {x["name"]: x for x in module.objects("user_group", organization=org)}
    target = p["new_name"] or p["name"]
    existing = found.get(p["name"]) or (found.get(target) if p["state"] == "present" else None)
    if p["state"] == "absent":
        return module.ensure("user_group", existing, {})
    wanted = module.values("user_group")[0]
    if existing is not None and existing["name"] != target:
        wanted["name"] = target
    result = module.ensure("user_group", existing, wanted, create={"organization_id": org, "name": target})
    if p["members"] is None:
        return result
    path = f"/groups/{result['id']}/members"
    members = module.client.get(path) if result.get("id") else []
    want = {x.strip().lower() for x in p["members"]}
    have = {x["username"]: x for x in members}
    added = sorted(want - have.keys())
    gone = [] if p["append"] else [x for x in members if x["source"] == "local" and x["username"] not in want]
    if not module.check_mode:
        for name in added:
            module.client.post(path, {"username": name})
        for x in gone:
            module.client.delete(f"{path}/{x['user_id']}")
    if added or gone:
        diff = result.setdefault("diff", {"before": {}, "after": {}})
        diff["before"]["members"] = sorted(have)
        diff["after"]["members"] = sorted((have.keys() | want) - {x["username"] for x in gone})
        result["changed"] = True
    result["members"] = sorted((have.keys() | want) - {x["username"] for x in gone})
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "description": {"type": "str"},
            "directory_groups": {"type": "list", "elements": "str"},
            "members": {"type": "list", "elements": "str"},
            "append": {"type": "bool", "default": False},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
