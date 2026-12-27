#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: export
short_description: Export the configuration of an organization or a team
version_added: "1.0.0"
description:
  - Returns what an organization or a team has in Glodrik, in the form that the collection's modules and roles take.
  - Secrets aren't in it, as Glodrik never returns them. RV(secrets) names what has some.
  - What Glodrik makes itself isn't in it either, as every organization and team gets it anyway, such as the
    management execution environment and the Run commands template with its project.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the organization.
    type: str
    required: true
  team:
    description:
      - Only what this team has.
    type: str
  kinds:
    description:
      - Only these kinds of objects.
    type: list
    elements: str
    choices:
      - organizations
      - zones
      - teams
      - user_groups
      - grants
      - credentials
      - execution_environments
      - gateways
      - projects
      - inventories
      - inventory_sources
      - inventory_hosts
      - inventory_groups
      - folders
      - templates
      - schedules
      - webhook_secrets
      - notifiers
      - notification_subscriptions
      - namespaces
      - remote_sources
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: Export a team's configuration
  glodrik.platform.export:
    organization: Platform
    team: Linux
  register: glodrik_export

- name: Write it to a file
  ansible.builtin.copy:
    content: "{{ glodrik_export.config | glodrik.platform.config_yaml }}"
    dest: glodrik_config/linux.yml
    mode: "0644"
"""

RETURN = r"""
config:
  description: A list for each kind of object. An entry has the options of the kind's module.
  returned: always
  type: dict
secrets:
  description: The objects with secrets, each with its kind, name, team and the options to add.
  returned: always
  type: list
  elements: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.export import Export
from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def work(module):
    p = module.params
    org, team = module.place()
    if isinstance(org, Planned) or isinstance(team, Planned):
        return {"config": {}, "secrets": []}
    return Export(module, org, team).run(p["kinds"])


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "kinds": {
                "type": "list",
                "elements": "str",
                "choices": [
                    "organizations",
                    "zones",
                    "teams",
                    "user_groups",
                    "grants",
                    "credentials",
                    "execution_environments",
                    "gateways",
                    "projects",
                    "inventories",
                    "inventory_sources",
                    "inventory_hosts",
                    "inventory_groups",
                    "folders",
                    "templates",
                    "schedules",
                    "webhook_secrets",
                    "notifiers",
                    "notification_subscriptions",
                    "namespaces",
                    "remote_sources",
                ],
            },
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
