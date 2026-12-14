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
  - Creates, changes and removes gateways (jump hosts) in Glodrik.
author:
  - René Koch (@scrat14)
options:
  address:
    description:
      - Its host name or IP address. Needed for a new gateway.
    type: str
  port:
    description:
      - Its SSH port. Glodrik takes 2222 for a new gateway.
    type: int
  via:
    description:
      - The name of the gateway it's reached through. An empty text removes it.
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
    return module.manage_owned("gateway", lambda existing, wanted, secrets: module.need(existing, "address"))


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "address": {"type": "str"},
            "port": {"type": "int"},
            "via": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
