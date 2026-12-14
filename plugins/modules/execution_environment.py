#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: execution_environment
short_description: Manage execution environments
version_added: "1.0.0"
description:
  - Creates, changes and removes execution environments in Glodrik.
author:
  - René Koch (@scrat14)
options:
  description:
    description:
      - A description.
    type: str
  image:
    description:
      - The container image, such as V(registry.example.com/ansible/ee-linux:1.4). Needed for a new one.
    type: str
  pull:
    description:
      - When workers pull the image. Glodrik takes V(missing) for a new one.
    type: str
    choices:
      - missing
      - always
      - never
  registry_credential:
    description:
      - The credential of the kind V(registry) to pull the image with. An empty text removes it.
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
  - glodrik.platform.owner
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: An execution environment from a private registry
  glodrik.platform.execution_environment:
    organization: Platform
    name: Linux EE
    image: registry.example.com/ansible/ee-linux:latest
    pull: always
    registry_credential: Container registry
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import OWNER, GlodrikModule


def work(module):
    return module.manage_owned(
        "execution_environment", lambda existing, wanted, secrets: module.need(existing, "image")
    )


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "description": {"type": "str"},
            "image": {"type": "str"},
            "pull": {"type": "str", "choices": ["missing", "always", "never"]},
            "registry_credential": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
