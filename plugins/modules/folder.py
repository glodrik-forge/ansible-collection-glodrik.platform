#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: folder
short_description: Manage folders for templates
version_added: "1.0.0"
description:
  - Creates and removes a team's folders for templates in Glodrik. Folders above a new one are created too.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the organization it's in.
    type: str
    required: true
  team:
    description:
      - The name of the team it belongs to.
    type: str
    required: true
  path:
    description:
      - Its path, such as V(Linux/Patching).
    type: str
    required: true
  new_path:
    description:
      - Moves or renames it. If there is none at O(path), the one at this path is used. The folder above has to exist.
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
- name: A folder for patching
  glodrik.platform.folder:
    organization: Platform
    team: Linux
    path: Servers/Patching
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
    org, team = module.place()
    found = {} if isinstance(team, Planned) else {tuple(x["path"]): x for x in module.objects("folder", team=team)}
    path = tuple(x for x in p["path"].split("/") if x)
    if not path:
        module.fail("path must not be empty")
    if p["state"] == "absent":
        return module.ensure("folder", found.get(path), {})
    target = tuple(x for x in (p["new_path"] or p["path"]).split("/") if x)
    if target != path and path in found and target not in found:
        above = found.get(target[:-1])
        if len(target) > 1 and above is None:
            module.fail(f"folder {'/'.join(target[:-1])!r} not found")
        wanted = {"name": target[-1], "parent_id": above["id"] if above else None}
        return module.ensure("folder", found[path], wanted)
    if target in found:
        return {"changed": False, "id": found[target]["id"], "object": found[target]}
    made, parent = None, None
    for n in range(1, len(target) + 1):
        if target[:n] in found:
            parent = found[target[:n]]["id"]
            continue
        place = {"team_id": team, "parent_id": parent}
        made = module.ensure("folder", None, {"name": target[n - 1]}, create=place)
        parent = made["id"] or Planned("/".join(target[:n]))
    made["diff"] = {"before": {}, "after": {"path": "/".join(target)}}
    return made


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str", "required": True},
            "path": {"type": "str", "required": True},
            "new_path": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
