#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: template
short_description: Manage templates
version_added: "1.0.0"
description:
  - Creates, changes and removes a team's templates in Glodrik.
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
  folder:
    description:
      - The path of its folder, such as V(Linux/Patching). Without it, the team's top level.
    type: str
  name:
    description:
      - Its name. A folder has only one template of this name.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used.
    type: str
  new_folder:
    description:
      - Moves it to this folder; an empty text to the team's top level.
    type: str
  description:
    description:
      - A description.
    type: str
  project:
    description:
      - The project with the playbook. Needed for a new template.
    type: str
  playbook:
    description:
      - The playbook's path in the project. Needed for a new template.
    type: str
  branch:
    description:
      - Another branch, tag or commit than the project's, if the project allows it. An empty text goes back to the
        project's.
    type: str
  inventory:
    description:
      - The inventory. Needed for a new template.
    type: str
  limit:
    description:
      - The hosts it runs on, as an Ansible limit; V(all) for every host. Needed for a new template.
    type: str
  credential:
    description:
      - The machine credential for hosts that get none from their host or group. An empty text removes it.
    type: str
  vault_credentials:
    description:
      - Its vault credentials.
    type: list
    elements: str
  application_credentials:
    description:
      - Credentials whose variables and files the job gets in its environment.
    type: list
    elements: str
  execution_environment:
    description:
      - Its execution environment. Without one, the team's or the organization's default is used. An empty text
        removes it.
    type: str
  prompts:
    description:
      - What a launch may choose instead of the template's settings.
    type: list
    elements: str
    choices:
      - inventory
      - credential
      - vault_credentials
      - application_credentials
      - execution_environment
      - branch
      - limit
      - extra_vars
  delegate_hosts:
    description:
      - Hosts and groups outside the limit that tasks delegate to.
    type: list
    elements: str
  strict_scope:
    description:
      - Whether the job reaches only the hosts in the limit and O(delegate_hosts).
    type: bool
  allow_simultaneous:
    description:
      - Whether its jobs may run at the same time.
    type: bool
  extra_vars:
    description:
      - Its extra variables. They replace all it has.
    type: dict
  survey:
    description:
      - >-
        Its survey: a dict with C(pages), as the survey editor shows it. An empty dict removes it.
      - P(glodrik.platform.from_aap_survey#filter) makes one from a survey of AWX or Ansible Automation Platform.
    type: dict
  timeout_seconds:
    description:
      - How many seconds a job may run. 0 is no limit.
    type: int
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
- name: A template that asks for the limit
  glodrik.platform.template:
    organization: Platform
    team: Linux
    folder: Servers/Patching
    name: Update servers
    project: Linux playbooks
    playbook: patching/update.yml
    inventory: Linux servers
    limit: all
    credential: Ansible SSH key
    prompts:
      - limit

- name: A template with a survey
  glodrik.platform.template:
    organization: Platform
    team: Linux
    name: Create a server
    project: Linux playbooks
    playbook: create.yml
    inventory: Linux servers
    limit: localhost
    survey:
      pages:
        - title: Server
          questions:
            - variable: server_size
              label: Size
              type: choice
              choices:
                - small
                - large
              default: small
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


def normal_survey(module, survey):
    """The survey as Glodrik stores it."""
    answer = module.client.post("/surveys/check", {"survey": survey})
    if answer["problems"]:
        problems = "; ".join(f"{x['path']}: {x['message']}" if x["path"] else x["message"] for x in answer["problems"])
        module.fail(f"survey: {problems}")
    return answer["survey"]


def work(module):
    p = module.params
    org, team = module.place()
    place = "/".join(x for x in (p["folder"] or "").split("/") if x)
    existing = module.template(f"{place}/{p['name']}", team)
    if p["state"] == "absent":
        return module.ensure("template", existing, {})
    moved = place if p["new_folder"] is None else p["new_folder"]
    target = p["new_name"] or p["name"]
    existing = existing or module.template(f"{moved}/{target}", team)
    module.need(existing, "project", "playbook", "inventory", "limit")
    wanted = module.values("template", org, team)[0]
    if wanted.get("survey"):
        wanted["survey"] = normal_survey(module, wanted["survey"])
    folder = module.folder(moved, team)
    if existing is None:
        return module.ensure("template", None, wanted, create={"team_id": team, "folder_id": folder, "name": target})
    if existing["name"] != target:
        wanted["name"] = target
    if existing["folder_id"] != folder:
        wanted["folder_id"] = folder
        if folder is None:
            wanted["team_id"] = team
    return module.ensure("template", existing, wanted)


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str", "required": True},
            "folder": {"type": "str"},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "new_folder": {"type": "str"},
            "description": {"type": "str"},
            "project": {"type": "str"},
            "playbook": {"type": "str"},
            "branch": {"type": "str"},
            "inventory": {"type": "str"},
            "limit": {"type": "str"},
            "credential": {"type": "str"},
            "vault_credentials": {"type": "list", "elements": "str"},
            "application_credentials": {"type": "list", "elements": "str"},
            "execution_environment": {"type": "str"},
            "prompts": {
                "type": "list",
                "elements": "str",
                "choices": [
                    "inventory",
                    "credential",
                    "vault_credentials",
                    "application_credentials",
                    "execution_environment",
                    "branch",
                    "limit",
                    "extra_vars",
                ],
            },
            "delegate_hosts": {"type": "list", "elements": "str"},
            "strict_scope": {"type": "bool"},
            "allow_simultaneous": {"type": "bool"},
            "extra_vars": {"type": "dict"},
            "survey": {"type": "dict"},
            "timeout_seconds": {"type": "int"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
