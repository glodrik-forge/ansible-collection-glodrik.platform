#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: inventory_source
short_description: Manage sources of an inventory
version_added: "1.0.0"
description:
  - Creates, changes and removes the sources that fill an inventory in Glodrik.
  - >-
    A new source holds nothing until it's synced: see M(glodrik.platform.sync).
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
  description:
    description:
      - A description.
    type: str
  kind:
    description:
      - >-
        Where the hosts come from: V(project) for inventory files or plugin configurations in a project. It can't
        change later.
    type: str
    choices:
      - project
      - netbox
      - foreman
      - aws
      - checkmk
  project:
    description:
      - >-
        For V(project): the project's name.
    type: str
  path:
    description:
      - >-
        For V(project): the file or directory in the project. V(/) is the whole project.
    type: str
  branch:
    description:
      - >-
        For V(project): another branch, tag or commit than the project's, if the project allows a branch per template
        (needs Glodrik 0.3.0 or later). Each sync then syncs it first. Not with O(sync_after_project). An empty text
        goes back to the project's.
    type: str
  limit:
    description:
      - >-
        The hosts it holds, as an Ansible limit (needs Glodrik 0.3.0 or later). An empty text is all.
    type: str
  verbosity:
    description:
      - How verbose C(ansible-inventory) is, V(0) to V(5) (needs Glodrik 0.3.0 or later).
    type: int
    choices: [0, 1, 2, 3, 4, 5]
  options:
    description:
      - >-
        For the other kinds: the inventory plugin's options, without the server and the login. They replace all it
        has.
    type: dict
  credentials:
    description:
      - The credentials it signs in with.
    type: list
    elements: str
  vault_credentials:
    description:
      - >-
        For V(project): the vault credentials for encrypted files.
    type: list
    elements: str
  execution_environment:
    description:
      - The execution environment it runs in instead of Glodrik's own. An empty text removes it.
    type: str
  proxy_credential:
    description:
      - The proxy credential. An empty text removes it.
    type: str
  ca_credential:
    description:
      - The CA credential for the server's certificate. An empty text removes it.
    type: str
  sync_after_project:
    description:
      - Whether it's synced after its project got a new commit.
    type: bool
  keep_if_unread:
    description:
      - Whether to keep its hosts if a part of it couldn't be read.
    type: bool
  update_on_launch:
    description:
      - Whether a launch syncs it first.
    type: bool
  update_cache_seconds:
    description:
      - >-
        For O(update_on_launch): how many seconds a sync counts as new enough.
    type: int
  timeout_seconds:
    description:
      - How many seconds a sync may take. 0 is no limit.
    type: int
  enabled_var:
    description:
      - >-
        A host variable that the source reports, or a path into one such as V(runtime.powerState), that says whether
        jobs include the host (needs Glodrik 0.3.0 or later). An empty text turns it off.
    type: str
  enabled_value:
    description:
      - >-
        With O(enabled_var), the value that means enabled, such as V(poweredOn). Without one, a true value means
        enabled: V(true), V(yes), V(on) or a number other than 0.
    type: str
  machine_credential:
    description:
      - >-
        The machine credential of the hosts it reports that get none from themselves or their groups (needs Glodrik
        0.3.0 or later). V(glodrik_credential) in its variables wins. An empty text removes it.
    type: str
  gateway:
    description:
      - >-
        The gateway or gateway group of the hosts it reports that get none from themselves or their groups (needs
        Glodrik 0.3.0 or later). V(glodrik_gateway) in its variables wins. An empty text removes it.
    type: str
  zone:
    description:
      - >-
        The worker zone its syncs run in, for a server only that zone reaches (needs Glodrik 0.3.0 or later). Not
        its hosts' zone: V(glodrik_zone) in its variables sets that. An empty text removes it: the main zone.
    type: str
  position:
    description:
      - Its place among the inventory's sources, from 1. The variables of later sources win.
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
- name: Hosts from inventory files in git
  glodrik.platform.inventory_source:
    organization: Platform
    inventory: Linux servers
    name: Git
    project: Linux inventory
    path: inventory/production
    sync_after_project: true

- name: Only the web servers, from the files of a test branch
  glodrik.platform.inventory_source:
    organization: Platform
    inventory: Test servers
    name: Git test branch
    project: Linux inventory
    path: inventory/production
    branch: test
    limit: web

- name: Hosts from NetBox
  glodrik.platform.inventory_source:
    organization: Platform
    inventory: Linux servers
    name: NetBox
    kind: netbox
    credentials:
      - NetBox
    options:
      group_by:
        - device_roles
      query_filters:
        - status: active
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

import posixpath

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org, team = module.place()
    inventory = module.container("inventory", p["inventory"], org, team)
    if inventory is None:
        return None
    path = f"/inventories/{inventory}/sources"
    found = [] if isinstance(inventory, Planned) else module.objects("inventory_source", path)
    target = p["new_name"] or p["name"]
    existing = next((x for x in found if x["name"] == p["name"]), None)
    if p["state"] == "absent":
        return module.ensure("inventory_source", existing, {}, path=path)
    existing = existing or next((x for x in found if x["name"] == target), None)
    if p["kind"] in (None, "project"):
        module.need(existing, "project", "path")
    if p["path"]:
        p["path"] = posixpath.normpath(p["path"]) if p["path"].strip("/") else "/"
    wanted = module.values("inventory_source", org, module.owner_of("inventory", inventory, org) or team)[0]
    if existing is not None and existing["name"] != target:
        wanted["name"] = target
    result = module.ensure("inventory_source", existing, wanted, create={"name": target}, path=path)
    if p["position"] is None:
        return result
    ids = [x["id"] for x in sorted(found, key=lambda x: x["position"])]
    own = result["id"] or target
    order = [x for x in ids if x != own]
    order.insert(max(p["position"] - 1, 0), own)
    if order != ids and (existing is not None or order != [*ids, own]):
        if not module.check_mode:
            module.client.post(f"{path}/order", {"ids": order})
        result["changed"] = True
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "inventory": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "description": {"type": "str"},
            "kind": {"type": "str", "choices": ["project", "netbox", "foreman", "aws", "checkmk"]},
            "project": {"type": "str"},
            "path": {"type": "str"},
            "branch": {"type": "str"},
            "limit": {"type": "str"},
            "verbosity": {"type": "int", "choices": [0, 1, 2, 3, 4, 5]},
            "options": {"type": "dict"},
            "credentials": {"type": "list", "elements": "str"},
            "vault_credentials": {"type": "list", "elements": "str"},
            "execution_environment": {"type": "str"},
            "proxy_credential": {"type": "str"},
            "ca_credential": {"type": "str"},
            "sync_after_project": {"type": "bool"},
            "keep_if_unread": {"type": "bool"},
            "update_on_launch": {"type": "bool"},
            "update_cache_seconds": {"type": "int"},
            "timeout_seconds": {"type": "int"},
            "enabled_var": {"type": "str"},
            "enabled_value": {"type": "str"},
            "machine_credential": {"type": "str"},
            "gateway": {"type": "str"},
            "zone": {"type": "str"},
            "position": {"type": "int"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
