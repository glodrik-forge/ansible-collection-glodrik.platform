#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: library_remote_source
short_description: Manage remote sources of the Library
version_added: "1.0.0"
description:
  - >-
    Creates, changes and removes remote sources: the Galaxy servers and git repositories that Glodrik's Library gets
    collections and roles from.
  - >-
    A new one has brought nothing until it's synced: see M(glodrik.platform.sync).
author:
  - René Koch (@scrat14)
options:
  description:
    description:
      - A description.
    type: str
  kind:
    description:
      - V(galaxy) for a Galaxy server or Automation Hub, V(git) for a repository with roles. It can't change later.
    type: str
    choices:
      - galaxy
      - git
  url:
    description:
      - The server's or the repository's URL. Not needed with a Galaxy credential or a project.
    type: str
  project:
    description:
      - >-
        For V(git): the project whose repository it uses. An empty text removes it.
    type: str
  credential:
    description:
      - The Galaxy or source control credential. An empty text removes it.
    type: str
  proxy_credential:
    description:
      - The proxy credential. An empty text removes it.
    type: str
  ca_credential:
    description:
      - The CA credential for the server's certificate. An empty text removes it.
    type: str
  zone:
    description:
      - >-
        The worker zone its syncs run in, for a server only that zone reaches (needs Glodrik 0.3.0 or later). An
        empty text removes it: the main zone.
    type: str
  skip_tls_verify:
    description:
      - Whether to accept any TLS certificate of the server.
    type: bool
  proxy_direct:
    description:
      - Whether to connect directly although the worker has a proxy.
    type: bool
  collections:
    description:
      - The collections to sync. The list replaces all it has.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - A collection, such as V(community.general), or a whole namespace.
        type: str
        required: true
      version:
        description:
          - A version or a range, such as C(>=9.0.0,<11.0.0).
        type: str
  roles:
    description:
      - The roles to sync. The list replaces all it has.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - A role, such as V(geerlingguy.docker), or a whole namespace.
        type: str
        required: true
      version:
        description:
          - The only version to sync.
        type: str
      path:
        description:
          - >-
            For V(git): the role's directory in the repository.
        type: str
  git_mode:
    description:
      - >-
        For V(git): what is a version, every tag or the commits of a branch.
    type: str
    choices:
      - tags
      - branch
  git_tag:
    description:
      - >-
        For V(git): the only tag to sync. An empty text goes back to all.
    type: str
  git_branch:
    description:
      - >-
        For V(git): the branch. An empty text goes back to the default branch.
    type: str
  version_regex:
    description:
      - Syncs only versions that match this regular expression. An empty text removes it.
    type: str
  latest_count:
    description:
      - Syncs only so many of the newest versions. V(0) is no limit.
    type: int
  ansible_version:
    description:
      - Syncs only versions that support this ansible-core version. An empty text removes it.
    type: str
  prereleases:
    description:
      - Whether to sync pre-releases.
    type: bool
  dependencies:
    description:
      - Whether to sync the collections that others depend on.
    type: bool
  timeout_seconds:
    description:
      - How many seconds a sync may take. 0 is no limit.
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
  - glodrik.platform.owner
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: Collections from Ansible Galaxy
  glodrik.platform.library_remote_source:
    organization: Platform
    name: Ansible Galaxy
    url: https://galaxy.ansible.com
    collections:
      - name: community.general
        version: ">=11.0.0"
      - name: ansible.posix
    latest_count: 3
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
    return module.manage_owned("remote_source")


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "description": {"type": "str"},
            "kind": {"type": "str", "choices": ["galaxy", "git"]},
            "url": {"type": "str"},
            "project": {"type": "str"},
            "credential": {"type": "str"},
            "proxy_credential": {"type": "str"},
            "ca_credential": {"type": "str"},
            "zone": {"type": "str"},
            "skip_tls_verify": {"type": "bool"},
            "proxy_direct": {"type": "bool"},
            "collections": {
                "type": "list",
                "elements": "dict",
                "options": {"name": {"type": "str", "required": True}, "version": {"type": "str"}},
            },
            "roles": {
                "type": "list",
                "elements": "dict",
                "options": {
                    "name": {"type": "str", "required": True},
                    "version": {"type": "str"},
                    "path": {"type": "str"},
                },
            },
            "git_mode": {"type": "str", "choices": ["tags", "branch"]},
            "git_tag": {"type": "str"},
            "git_branch": {"type": "str"},
            "version_regex": {"type": "str"},
            "latest_count": {"type": "int"},
            "ansible_version": {"type": "str"},
            "prereleases": {"type": "bool"},
            "dependencies": {"type": "bool"},
            "timeout_seconds": {"type": "int"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
