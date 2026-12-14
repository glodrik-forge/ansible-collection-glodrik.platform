#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: notifier
short_description: Manage notifiers
version_added: "1.0.0"
description:
  - >-
    Creates, changes and removes notifiers in Glodrik: where notifications go.
  - M(glodrik.platform.notification_subscription) says what they notify about.
author:
  - René Koch (@scrat14)
options:
  description:
    description:
      - A description.
    type: str
  kind:
    description:
      - Where it sends to. It can't change later.
    type: str
    choices:
      - email
      - teams
      - slack
  credential:
    description:
      - >-
        For V(email): the credential of the kind V(smtp). For V(teams): the Entra app, if the webhook needs one. An
        empty text removes it.
    type: str
  sender:
    description:
      - >-
        For V(email): the sender's address.
    type: str
  recipients:
    description:
      - >-
        For V(email): the recipients' addresses.
    type: list
    elements: str
  notify_launcher:
    description:
      - >-
        For V(email): whether whoever launched the job gets it too.
    type: bool
  webhook_url:
    description:
      - >-
        For V(teams) and V(slack): the webhook's URL. Glodrik treats it as a secret.
    type: str
  timezone:
    description:
      - The time zone of the times in its messages.
    type: str
  include_output:
    description:
      - Whether messages contain output of failed jobs.
    type: bool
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
  - glodrik.platform.owner
  - glodrik.platform.secrets
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: Mails to the team
  glodrik.platform.notifier:
    organization: Platform
    team: Linux
    name: Team mailbox
    kind: email
    credential: Mail server
    sender: glodrik@example.com
    recipients:
      - linux@example.com
    timezone: Europe/Vienna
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import OWNER, SECRETS, GlodrikModule


def work(module):
    return module.manage_owned("notifier")


def main():
    module = GlodrikModule(
        argument_spec={
            **SECRETS,
            **OWNER,
            "description": {"type": "str"},
            "kind": {"type": "str", "choices": ["email", "teams", "slack"]},
            "credential": {"type": "str"},
            "sender": {"type": "str"},
            "recipients": {"type": "list", "elements": "str"},
            "notify_launcher": {"type": "bool"},
            "webhook_url": {"type": "str", "no_log": True},
            "timezone": {"type": "str"},
            "include_output": {"type": "bool"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
