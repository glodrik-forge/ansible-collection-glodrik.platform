#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: organization
short_description: Manage organizations
version_added: "1.0.0"
description:
  - Creates, changes and removes organizations in Glodrik.
  - The options for defaults name credentials and execution environments that the organization owns, so they can only
    be set once these exist.
author:
  - René Koch (@scrat14)
options:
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
  galaxy_credentials:
    description:
      - >-
        The Galaxy servers its projects install collections and roles from, in this order: names of credentials of
        the kind V(galaxy).
      - V(library) is the organization's own Library.
    type: list
    elements: str
  default_credential:
    description:
      - The machine credential for hosts that get none from anywhere else. An empty text removes it.
    type: str
  default_vault_credentials:
    description:
      - Vault credentials for every job of the organization.
    type: list
    elements: str
  default_execution_environment:
    description:
      - What its templates run in that have no execution environment of their own or of their team. An empty text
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
- name: Create an organization
  glodrik.platform.organization:
    name: Platform
    description: Servers and everything on them

- name: Set what its jobs use if nothing else is set
  glodrik.platform.organization:
    name: Platform
    galaxy_credentials:
      - library
      - Automation Hub
    default_credential: Ansible SSH key
    default_execution_environment: Linux EE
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

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import FIELDS
from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    found = {x["name"]: x for x in module.objects("organization")}
    target = p["new_name"] or p["name"]
    existing = found.get(p["name"]) or (found.get(target) if p["state"] == "present" else None)
    wanted = {}
    if p["state"] == "present":
        org = existing["id"] if existing else module.missing("organization", p["name"]) if module.check_mode else None
        wanted = module.values("organization")[0]
        if existing is not None and existing["name"] != target:
            wanted["name"] = target
        given = {k: v for k, v in p.items() if k in FIELDS["organization_defaults"] and v is not None}
        if given and org is None:
            # They name objects the organization owns: it has to exist first.
            made = module.ensure("organization", None, wanted, create={"name": target})
            module.forget()
            defaults = module.values("organization_defaults", made["id"])[0]
            made["object"] = module.client.patch(f"/organizations/{made['id']}", defaults)
            return made
        wanted.update(module.values("organization_defaults", org)[0] if given else {})
    return module.ensure("organization", existing, wanted, create={"name": target})


def main():
    module = GlodrikModule(
        argument_spec={
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "description": {"type": "str"},
            "galaxy_credentials": {"type": "list", "elements": "str"},
            "default_credential": {"type": "str"},
            "default_vault_credentials": {"type": "list", "elements": "str"},
            "default_execution_environment": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
