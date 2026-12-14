#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: library_namespace
short_description: Manage namespaces of the Library
version_added: "1.0.0"
description:
  - Creates, changes and removes namespaces in Glodrik's Library. A namespace can only be removed when it's empty.
author:
  - René Koch (@scrat14)
options:
  name:
    description:
      - >-
        Its name: lowercase letters, digits and underscores. An organization has only one namespace of this name,
        and it can't be renamed.
    type: str
    required: true
  organization:
    description:
      - The name of the organization it's in.
    type: str
    required: true
  team:
    description:
      - The name of the team that owns it. Without it, the organization itself does.
    type: str
  new_team:
    description:
      - Moves it to this team of the organization; an empty text to the organization itself.
    type: str
  description:
    description:
      - A description.
    type: str
  links:
    description:
      - Links on its page. The list replaces all links.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - The link's text.
        type: str
        required: true
      url:
        description:
          - Its address.
        type: str
        required: true
  avatar:
    description:
      - The path of an image file on the machine the module runs on (PNG, JPEG, GIF, WebP or SVG, at most 512 KB). An
        empty text removes the image.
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
- name: A namespace for the team's collections
  glodrik.platform.library_namespace:
    organization: Platform
    team: Linux
    name: linux
    description: Collections of the Linux team
    links:
      - name: Repositories
        url: https://git.example.com/linux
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

import hashlib

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    result = module.manage_owned("namespace")
    if p["avatar"] is None or p["state"] == "absent":
        return result
    have = result["object"].get("avatar_sha256")
    data = None
    if p["avatar"]:
        try:
            with open(p["avatar"], "rb") as f:
                data = f.read()
        except OSError as e:
            module.fail(f"avatar: {e}")
    if have == (hashlib.sha256(data).hexdigest() if data else None):
        return result
    result["changed"] = True
    if not module.check_mode:
        path = f"/namespaces/{result['id']}/avatar"
        if data:
            result["object"] = module.client.request("PUT", path, body=data)
        else:
            result["object"] = module.client.delete(path)
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "name": {"type": "str", "required": True},
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "new_team": {"type": "str"},
            "description": {"type": "str"},
            "links": {
                "type": "list",
                "elements": "dict",
                "options": {"name": {"type": "str", "required": True}, "url": {"type": "str", "required": True}},
            },
            "avatar": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
