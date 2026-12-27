#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: inventory_host
short_description: Manage hosts of an inventory
version_added: "1.0.0"
description:
  - Creates, changes and removes hosts of an inventory in Glodrik.
  - For a host that an inventory source reports, only O(credential), O(gateway), O(zone) and O(enabled) can change.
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
  address:
    description:
      - Its address. A new host without one gets its name.
    type: str
  port:
    description:
      - The port to connect to. V(0) goes back to its groups' or credential's.
    type: int
  variables:
    description:
      - Its variables. They replace all it has. Connection settings that Glodrik manages can't be in it.
    type: dict
  credential:
    description:
      - Its machine credential. An empty text removes it.
    type: str
  gateway:
    description:
      - The gateway it's reached through. An empty text removes it.
    type: str
  zone:
    description:
      - >-
        The worker zone whose workers run its jobs (needs Glodrik 0.3.0 or later). An empty text removes it: its
        groups', else the inventory's.
    type: str
  enabled:
    description:
      - Whether jobs include it. A disabled host stays in the inventory (needs Glodrik 0.3.0 or later).
      - A host that a source's O(glodrik.platform.inventory_source#module:enabled_var) disables stays out of jobs
        either way.
    type: bool
  host_request_token:
    description:
      - The host's token for host requests of templates that take tokens (needs Glodrik 0.3.0 or later).
      - V(present) makes one if the host has none. V(new) makes a new one each time; the old one stops working.
      - A token made is in the result's RV(host_request_token), only then. Jobs of such templates hand it to the host
        as C(glodrik_host_request_token), too.
      - A host that is removed loses its token, also if it's made again with the same name.
    type: str
    choices:
      - present
      - new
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
- name: A host behind a gateway
  glodrik.platform.inventory_host:
    organization: Platform
    inventory: Linux servers
    name: web1.example.com
    address: 192.0.2.10
    gateway: DMZ
    variables:
      http_port: 8080

- name: Leave a host out of jobs while it's being repaired
  glodrik.platform.inventory_host:
    organization: Platform
    inventory: Linux servers
    name: web2.example.com
    enabled: false

- name: A host that asks for its configuration with a token of its own
  glodrik.platform.inventory_host:
    organization: Platform
    inventory: Linux servers
    name: web3.example.com
    host_request_token: present
  register: glodrik_host
  no_log: true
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
host_request_token:
  description: The host's new token for host requests. Glodrik shows it only once, when it's made.
  returned: when O(host_request_token) made one, not in check mode
  type: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import SECRET, GlodrikModule, Planned


def work(module):
    p = module.params
    org, team = module.place()
    inventory = module.container("inventory", p["inventory"], org, team)
    if inventory is None:
        return None
    path = f"/inventories/{inventory}/hosts"
    found = [] if isinstance(inventory, Planned) else module.objects("inventory_host", path)
    target = p["new_name"] or p["name"]
    existing = next((x for x in found if x["name"] == p["name"]), None)
    if p["state"] == "absent":
        return module.ensure("inventory_host", existing, {}, path=path)
    existing = existing or next((x for x in found if x["name"] == target), None)
    wanted = module.values("inventory_host", org, module.owner_of("inventory", inventory, org) or team)[0]
    if existing is None:
        wanted["address"] = wanted.get("address") or target
    elif existing["name"] != target:
        wanted["name"] = target
    result = module.ensure("inventory_host", existing, wanted, create={"name": target}, path=path)
    if p["host_request_token"]:
        token(module, result, path)
    return result


def token(module, result, path):
    """A token for the host's host requests, if it has none or a new one is wanted."""
    has = bool((result.get("object") or {}).get("host_request_token"))
    if has and module.params["host_request_token"] == "present":
        return
    if not module.check_mode:
        result["host_request_token"] = module.client.post(f"{path}/{result['id']}/host-request-token", {})["token"]
        result["object"]["host_request_token"] = True
    result["changed"] = True
    diff = result.setdefault("diff", {"before": {}, "after": {}})
    diff["before"]["host_request_token"] = SECRET if has else None
    diff["after"]["host_request_token"] = SECRET + (" (new)" if has else "")


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "inventory": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "address": {"type": "str"},
            "port": {"type": "int"},
            "variables": {"type": "dict"},
            "credential": {"type": "str"},
            "gateway": {"type": "str"},
            "zone": {"type": "str"},
            "enabled": {"type": "bool"},
            "host_request_token": {"type": "str", "choices": ["present", "new"], "no_log": False},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
