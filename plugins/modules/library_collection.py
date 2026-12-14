#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: library_collection
short_description: Manage collections and roles in the Library
version_added: "1.0.0"
description:
  - Marks a collection or role in Glodrik's Library as deprecated, and removes it or one of its versions.
  - M(glodrik.platform.library_publish) and M(glodrik.platform.sync) bring them in.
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
      - Its name with the namespace, such as V(linux.base).
    type: str
    required: true
  kind:
    description:
      - What it is.
    type: str
    default: collection
    choices:
      - collection
      - role
  deprecated:
    description:
      - Whether it's deprecated. C(ansible-galaxy) warns about it then.
    type: bool
  version:
    description:
      - >-
        With O(state=absent): the only version to remove. Without it, all are removed.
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
- name: Deprecate a collection
  glodrik.platform.library_collection:
    organization: Platform
    name: linux.old
    deprecated: true

- name: Remove one version of a role
  glodrik.platform.library_collection:
    organization: Platform
    kind: role
    name: linux.chrony
    version: 1.0.0
    state: absent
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
    namespace, dot, name = p["name"].partition(".")
    if not name:
        module.fail(f"name: such as linux.base, not {p['name']!r}")
    org = module.organization()
    if org is None:
        return None
    found = [] if isinstance(org, Planned) else module.client.get("/collections", organization=org, kind=p["kind"])
    existing = next((x for x in found if (x["namespace"], x["name"]) == (namespace, name)), None)
    if p["state"] == "absent" and p["version"] and existing is not None:
        versions = module.client.get(f"/collections/{existing['id']}")["versions"]
        existing = next((x for x in versions if x["version"] == p["version"]), None)
        return module.ensure("collection_version", existing, {}, path="/collection-versions")
    if p["state"] == "present" and existing is None:
        module.missing(p["kind"], p["name"])
        return {"changed": True}
    wanted = {} if p["deprecated"] is None else {"deprecated": p["deprecated"]}
    return module.ensure("collection", existing, wanted, path="/collections")


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "kind": {"type": "str", "default": "collection", "choices": ["collection", "role"]},
            "deprecated": {"type": "bool"},
            "version": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
