#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: user
short_description: Manage users
version_added: "1.0.0"
description:
  - Creates, changes and removes Glodrik's own users. Needs a system admin.
  - Users who sign in through single sign-on are created by Glodrik.
author:
  - René Koch (@scrat14)
options:
  username:
    description:
      - The name they sign in with. Glodrik stores it in lowercase.
    type: str
    required: true
  full_name:
    description:
      - Their name.
    type: str
  email:
    description:
      - Their e-mail address.
    type: str
  is_admin:
    description:
      - Whether they're a system admin.
    type: bool
  disabled:
    description:
      - Whether they can't sign in.
    type: bool
  password:
    description:
      - Their password, at least 12 characters. Needed for a new user.
    type: str
  update_password:
    description:
      - V(on_create) sets the password of new users only.
      - V(always) sets it every time. This ends the user's sessions, and the task always reports a change.
    type: str
    default: on_create
    choices:
      - on_create
      - always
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
- name: Create a user for automation
  glodrik.platform.user:
    username: ci
    full_name: CI pipeline
    password: "{{ glodrik_ci_password }}"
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    name = p["username"].strip().lower()
    existing = next((x for x in module.objects("user") if x["username"] == name), None)
    if p["state"] == "absent":
        return module.ensure("user", existing, {})
    wanted = module.values("user")[0]
    secrets = {}
    if existing is None:
        if not p["password"]:
            module.fail(f"{name!r} doesn't exist yet: password needed to make it")
        secrets = {"password": p["password"]}
    else:
        if p["disabled"] is not None:
            wanted["disabled"] = p["disabled"]
        if p["password"] and p["update_password"] == "always":
            secrets = {"password": p["password"]}
    result = module.ensure("user", existing, wanted, secrets, create={"username": name}, update_secrets=True)
    if existing is None and p["disabled"]:
        result["object"]["disabled"] = True
        if not module.check_mode:
            result["object"] = module.client.patch(f"/users/{result['id']}", {"disabled": True})
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "username": {"type": "str", "required": True},
            "full_name": {"type": "str"},
            "email": {"type": "str"},
            "is_admin": {"type": "bool"},
            "disabled": {"type": "bool"},
            "password": {"type": "str", "no_log": True},
            "update_password": {
                "no_log": False,
                "type": "str",
                "default": "on_create",
                "choices": ["on_create", "always"],
            },
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
