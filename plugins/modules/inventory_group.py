#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: inventory_group
short_description: Manage groups of an inventory
version_added: "1.0.0"
description:
  - Creates, changes and removes groups of hosts in an inventory in Glodrik.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the inventory's organization.
    type: str
    required: true
  team:
    description:
      - The name of the team that owns the inventory. Without it, the inventory is found by its name alone.
    type: str
  inventory:
    description:
      - The inventory's name.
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
  hosts:
    description:
      - The names of its hosts. Hosts that an inventory source put there stay.
    type: list
    elements: str
  children:
    description:
      - The names of its child groups. Those that an inventory source put there stay.
    type: list
    elements: str
  append:
    description:
      - V(true) adds O(hosts) and O(children) and keeps the others.
    type: bool
    default: false
  variables:
    description:
      - Its variables. They replace all it has. Connection settings that Glodrik manages can't be in it.
    type: dict
  priority:
    description:
      - >-
        Which variables win among groups of the same depth: those of the highest priority.
    type: int
  credential:
    description:
      - The machine credential for its hosts. An empty text removes it.
    type: str
  gateway:
    description:
      - The gateway its hosts are reached through. An empty text removes it.
    type: str
  zone:
    description:
      - >-
        The worker zone of its hosts that have none of their own (needs Glodrik 0.3.0 or later). An empty text
        removes it.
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
- name: A group of web servers
  glodrik.platform.inventory_group:
    organization: Platform
    inventory: Linux servers
    name: webservers
    hosts:
      - web1.example.com
      - web2.example.com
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
    org, team = module.place()
    inventory = module.container("inventory", p["inventory"], org, team)
    if inventory is None:
        return None
    path = f"/inventories/{inventory}/groups"
    found = [] if isinstance(inventory, Planned) else module.objects("inventory_group", path)
    target = p["new_name"] or p["name"]
    existing = next((x for x in found if x["name"] == p["name"]), None)
    if p["state"] == "absent":
        return module.ensure("inventory_group", existing, {}, path=path)
    existing = existing or next((x for x in found if x["name"] == target), None)
    wanted = module.values("inventory_group", org, module.owner_of("inventory", inventory, org) or team)[0]
    for key in ("hosts", "children"):
        if existing is not None and key in wanted:
            keep = existing[key] if p["append"] else existing[f"sourced_{key}"]
            wanted[key] = sorted({*wanted[key], *keep})
    if existing is not None and existing["name"] != target:
        wanted["name"] = target
    return module.ensure("inventory_group", existing, wanted, create={"name": target}, path=path)


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "inventory": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "hosts": {"type": "list", "elements": "str"},
            "children": {"type": "list", "elements": "str"},
            "append": {"type": "bool", "default": False},
            "variables": {"type": "dict"},
            "priority": {"type": "int"},
            "credential": {"type": "str"},
            "gateway": {"type": "str"},
            "zone": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
