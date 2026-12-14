#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: webhook_secret
short_description: Manage the webhook secrets of a project
version_added: "1.0.0"
description:
  - Creates and removes the secrets that git servers sync a project with when somebody pushes.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the project's organization.
    type: str
    required: true
  team:
    description:
      - The name of the team that owns the project. Without it, the project is found by its name alone.
    type: str
  project:
    description:
      - The project's name.
    type: str
    required: true
  name:
    description:
      - The secret's name, such as the git server's.
    type: str
    required: true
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
- name: A secret for the git server's webhook
  glodrik.platform.webhook_secret:
    organization: Platform
    project: Linux playbooks
    name: GitLab
  register: glodrik_webhook
  no_log: true
"""

RETURN = r"""
id:
  description: The ID.
  returned: when it exists, or existed before it was removed
  type: str
object:
  description: It as Glodrik's API returns it, without the secret.
  returned: when O(state=present)
  type: dict
webhook_url:
  description: The URL the git server calls.
  returned: when the project exists
  type: str
secret:
  description: The secret. Glodrik shows it only once, when it's made.
  returned: when the secret is new
  type: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org, team = module.place()
    project = module.container("project", p["project"], org, team)
    if project is None:
        return None
    path = f"/projects/{project}/webhook-secrets"
    hooks = {"secrets": [], "path": None} if isinstance(project, Planned) else module.client.get(path)
    existing = next((x for x in hooks["secrets"] if x["name"] == p["name"]), None)
    if existing is not None and p["state"] == "present":
        result = {"changed": False, "id": existing["id"], "object": existing}
    else:
        result = module.ensure("webhook_secret", existing, {"name": p["name"]}, path=path)
    if hooks["path"]:
        result["webhook_url"] = module.client.url + hooks["path"]
    result["secret"] = (result.get("object") or {}).pop("secret", None)
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "project": {"type": "str", "required": True},
            "name": {"type": "str", "required": True},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
