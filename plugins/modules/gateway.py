#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: gateway
short_description: Manage gateways
version_added: "1.0.0"
description:
  - Creates, changes and removes gateways (jump hosts) and gateway groups in Glodrik.
  - >-
    A gateway group has gateways as members and is used like a gateway. Each job gets one member its worker reaches,
    the one with the fewest running jobs.
author:
  - René Koch (@scrat14)
options:
  kind:
    description:
      - V(gateway) for a gateway, V(group) for a gateway group. It can't change later.
      - Glodrik takes V(gateway) for a new one.
    type: str
    choices:
      - gateway
      - group
  address:
    description:
      - Its host name or IP address. Needed for a new gateway, not for a group.
    type: str
  port:
    description:
      - Its SSH port. Glodrik takes 2222 for a new gateway. Not for a group.
    type: int
  via:
    description:
      - The name of the gateway or gateway group it's reached through. An empty text removes it. Not for a group.
    type: str
  members:
    description:
      - The names of a group's gateways, in its organization. They replace all it has. Needed for a new group.
      - Groups can't be members.
    type: list
    elements: str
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
  - glodrik.platform.owner
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: A gateway into the DMZ
  glodrik.platform.gateway:
    organization: Platform
    name: DMZ
    address: gateway.dmz.example.com

- name: Two gateways into the DMZ that share its hosts
  glodrik.platform.gateway:
    organization: Platform
    name: DMZ pool
    kind: group
    members:
      - DMZ
      - DMZ 2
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import OWNER, GlodrikModule


def work(module):
    def prepare(existing, wanted, secrets):
        group = (existing or {}).get("kind", module.params["kind"]) == "group"
        module.need(existing, "members" if group else "address")

    return module.manage_owned("gateway", prepare)


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "kind": {"type": "str", "choices": ["gateway", "group"]},
            "address": {"type": "str"},
            "port": {"type": "int"},
            "via": {"type": "str"},
            "members": {"type": "list", "elements": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
