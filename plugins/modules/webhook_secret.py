#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: webhook_secret
short_description: Manage the webhook secrets of a project or a template
version_added: "1.0.0"
description:
  - Creates and removes the secrets that git servers sync a project with when somebody pushes.
  - >-
    Creates, changes and removes the secrets that other systems launch a template with (needs Glodrik 0.3.0 or
    later). The template's O(glodrik.platform.template#module:webhook_enabled) turns its webhook on.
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
      - The name of the team that owns the project or the template. Without it, the project is found by its name
        alone.
      - Needed for a template.
    type: str
  project:
    description:
      - The project's name.
      - One of O(project) and O(template) is required.
    type: str
  template:
    description:
      - The template, with its folder, such as V(Servers/Patching/Update servers).
    type: str
  name:
    description:
      - The secret's name, such as the calling system's.
    type: str
    required: true
  source:
    description:
      - For a template, what calls with the secret. V(generic) is any system that sends the secret in a header or
        signs the body with it. V(bitbucket) is Bitbucket Data Center.
      - A git server needs a template of a git project.
      - Defaults to V(generic) for a new secret.
    type: str
    choices:
      - generic
      - github
      - gitlab
      - gitea
      - bitbucket
  credential:
    description:
      - For a template and a git server's O(source), the source control credential that reports each job's result
        to the commit. An empty string removes it.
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
- name: A secret for the git server's webhook
  glodrik.platform.webhook_secret:
    organization: Platform
    project: Linux playbooks
    name: GitLab
  register: glodrik_webhook
  no_log: true

- name: A secret for GitLab pipelines that launch a template and see its result
  glodrik.platform.webhook_secret:
    organization: Platform
    team: Linux
    template: Patching/Update servers
    name: GitLab
    source: gitlab
    credential: GitLab token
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
  description: The URL the git server or the other system calls.
  returned: when the project or the template exists
  type: str
secret:
  description: The secret. Glodrik shows it only once, when it's made.
  returned: when the secret is new
  type: str
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def holder(module, org, team):
    """(the path of the secrets, whether it's a template) for the project or the template; None if it doesn't exist
    and the secret should be absent."""
    p = module.params
    if p["project"]:
        project = module.container("project", p["project"], org, team)
        return project and (f"/projects/{project}/webhook-secrets", isinstance(project, Planned))
    if not p["team"]:
        module.fail("team is required for a template")
    found = module.template(p["template"], team)
    if found is None:
        if p["state"] == "absent":
            return None
        return f"/templates/{module.missing('template', p['template'])}/webhook-secrets", True
    return f"/templates/{found['id']}/webhook-secrets", False


def work(module):
    p = module.params
    if p["project"] and (p["source"] or p["credential"] is not None):
        module.fail("source and credential are only for a template")
    org, team = module.place()
    found = holder(module, org, team)
    if found is None:
        return None
    path, planned = found
    hooks = {"secrets": [], "path": None} if planned else module.client.get(path)
    existing = next((x for x in hooks["secrets"] if x["name"] == p["name"]), None)
    wanted = {"name": p["name"]}
    if p["template"]:
        source = p["source"] or (existing or {}).get("source") or "generic"
        cred = (existing or {}).get("credential_id")
        if cred:
            module.objects("credential", organization=org)  # its name, for the diff
        if p["credential"] is not None:
            cred = module.ref("credential", p["credential"], org, team) if p["credential"] else None
        wanted.update(source=source, credential_id=cred)
    if existing is not None and p["state"] == "present":
        result = change(module, existing, wanted, path)
    else:
        result = module.ensure("webhook_secret", existing, wanted, path=path)
    if hooks["path"]:
        result["webhook_url"] = module.client.url + hooks["path"]
    result["secret"] = (result.get("object") or {}).pop("secret", None)
    return result


def change(module, existing, wanted, path):
    """A template's secret with another source or credential. The API takes all its fields at once."""
    differ = {k: v for k, v in wanted.items() if existing.get(k) != v}
    if not differ:
        return {"changed": False, "id": existing["id"], "object": existing}
    made = {**existing, **wanted} if module.check_mode else module.client.patch(f"{path}/{existing['id']}", wanted)
    diff = module._before_after({k: existing.get(k) for k in differ}, differ)
    return {"changed": True, "id": existing["id"], "object": made, "diff": diff}


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "project": {"type": "str"},
            "template": {"type": "str"},
            "name": {"type": "str", "required": True},
            "source": {"type": "str", "choices": ["generic", "github", "gitlab", "gitea", "bitbucket"]},
            "credential": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
        required_one_of=[("project", "template")],
        mutually_exclusive=[("project", "template")],
    )
    module.run(work)


if __name__ == "__main__":
    main()
