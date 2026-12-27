#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: inventory
short_description: Manage inventories
version_added: "1.0.0"
description:
  - Creates, changes and removes inventories in Glodrik.
  - >-
    Hosts, groups and sources have modules of their own: M(glodrik.platform.inventory_host),
    M(glodrik.platform.inventory_group) and M(glodrik.platform.inventory_source).
author:
  - René Koch (@scrat14)
options:
  description:
    description:
      - A description.
    type: str
  variables:
    description:
      - Its own variables. They replace all it has. Connection settings that Glodrik manages can't be in it.
    type: dict
  gateway:
    description:
      - >-
        The name of the gateway or gateway group for hosts that get none from themselves or their groups. An empty
        text removes it.
    type: str
  zone:
    description:
      - >-
        The worker zone of hosts that get none from themselves or their groups (needs Glodrik 0.3.0 or later). An
        empty text removes it: the main zone.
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
- name: An inventory with a variable for every host
  glodrik.platform.inventory:
    organization: Platform
    team: Linux
    name: Linux servers
    variables:
      ntp_server: ntp.example.com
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
    return module.manage_owned("inventory")


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "description": {"type": "str"},
            "variables": {"type": "dict"},
            "gateway": {"type": "str"},
            "zone": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
