#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: api_token
short_description: Manage personal API tokens
version_added: "1.0.0"
description:
  - Creates and revokes personal API tokens of the user the module signs in as.
author:
  - René Koch (@scrat14)
options:
  name:
    description:
      - The token's name.
    type: str
    required: true
  expires_days:
    description:
      - For how many days a new token is valid. V(0) is forever.
    type: int
    default: 90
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
- name: A token for the next plays, made with the admin's password
  glodrik.platform.api_token:
    glodrik_username: admin
    glodrik_password: "{{ glodrik_admin_password }}"
    name: Configuration
    expires_days: 365
  register: glodrik_api_token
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    path = "/me/tokens"
    existing = next((x for x in module.client.get(path) if x["name"] == p["name"]), None)
    create = {"name": p["name"], "expires_days": p["expires_days"]}
    if existing is None and p["state"] == "present" and not module.check_mode:
        made = module.client.post(path, {**create, "expires_days": p["expires_days"] or None})
        token = made.pop("token")
        return {"changed": True, "id": made["id"], "object": made, "token": token}
    return module.ensure("api_token", existing, {}, create=create, path=path)


def main():
    module = GlodrikModule(
        argument_spec={
            "name": {"type": "str", "required": True},
            "expires_days": {"type": "int", "default": 90},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
