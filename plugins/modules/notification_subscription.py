#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: notification_subscription
short_description: Manage what a notifier notifies about
version_added: "1.0.0"
description:
  - Attaches a notifier to a place in Glodrik, for some events, and detaches it.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the organization.
    type: str
    required: true
  notifier:
    description:
      - The notifier's name.
    type: str
    required: true
  scope_type:
    description:
      - What it's attached to. It notifies about everything in there.
    type: str
    default: organization
    choices:
      - organization
      - team
      - folder
      - template
      - project
      - inventory
      - namespace
      - remote_source
  scope_name:
    description:
      - The name of the object, for anything but the organization. A folder or template with its path, such as
        V(Servers/Patching).
    type: str
  scope_team:
    description:
      - The name of the team that has the object. Needed for folders and templates; the others are found by their name
        alone without it.
    type: str
  events:
    description:
      - The events. Needed for a new subscription.
    type: list
    elements: str
    choices:
      - started
      - succeeded
      - failed
      - not_started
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
- name: Mail the team about failed jobs
  glodrik.platform.notification_subscription:
    organization: Platform
    notifier: Team mailbox
    scope_type: team
    scope_name: Linux
    events:
      - failed
      - not_started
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
    org = module.organization()
    if org is None:
        return None
    team = module.team(p["scope_team"], org)
    scope = module.scope(p["scope_type"], p["scope_name"], org, team)
    if scope is None:
        return None
    owner = scope if p["scope_type"] == "team" else team
    if p["state"] == "absent" and all(
        x["name"] != p["notifier"] and x["id"] != p["notifier"] for x in module.objects("notifier", organization=org)
    ):
        return None
    notifier = module.ref("notifier", p["notifier"], org, owner)
    path = "/notification-subscriptions"
    found = []
    if not isinstance(scope, Planned):
        found = module.client.get(path, scope_type=p["scope_type"], scope_id=scope)
    existing = next((x for x in found if x["notifier_id"] == notifier), None)
    wanted = {}
    if p["state"] == "present":
        if existing is None and not p["events"]:
            module.fail("events is needed to attach the notifier")
        if p["events"] and (existing is None or set(existing["events"]) != set(p["events"])):
            wanted["events"] = sorted(set(p["events"]))
    create = {"notifier_id": notifier, "scope_type": p["scope_type"], "scope_id": scope}
    return module.ensure("notification_subscription", existing, wanted, create=create, path=path)


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "notifier": {"type": "str", "required": True},
            "scope_type": {
                "type": "str",
                "default": "organization",
                "choices": [
                    "organization",
                    "team",
                    "folder",
                    "template",
                    "project",
                    "inventory",
                    "namespace",
                    "remote_source",
                ],
            },
            "scope_name": {"type": "str"},
            "scope_team": {"type": "str"},
            "events": {"type": "list", "elements": "str", "choices": ["started", "succeeded", "failed", "not_started"]},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
