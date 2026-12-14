#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: project
short_description: Manage projects
version_added: "1.0.0"
description:
  - Creates, changes and removes projects in Glodrik.
  - >-
    A new project is empty until it's synced: see M(glodrik.platform.sync).
author:
  - René Koch (@scrat14)
options:
  description:
    description:
      - A description.
    type: str
  kind:
    description:
      - V(git) for a repository, V(local) for a directory on the worker. It can't change later.
    type: str
    choices:
      - git
      - local
  url:
    description:
      - The repository's URL. Needed for a new git project.
    type: str
  branch:
    description:
      - The branch, tag or commit. Without it, the repository's default branch; an empty text goes back to that.
    type: str
  path:
    description:
      - >-
        For V(local): the directory on the worker.
    type: str
  credential:
    description:
      - The source control credential. An empty text removes it.
    type: str
  update_on_launch:
    description:
      - Whether a launch syncs it first.
    type: bool
  update_cache_seconds:
    description:
      - >-
        For O(update_on_launch): how many seconds a sync counts as new enough.
    type: int
  allow_branch_override:
    description:
      - Whether templates may use another branch.
    type: bool
  sync_on_push:
    description:
      - Whether a webhook of the git server may sync it.
    type: bool
  track_submodules:
    description:
      - Whether submodules follow their branches instead of the commits in the repository.
    type: bool
  lfs:
    description:
      - Whether to fetch files from Git LFS.
    type: bool
  skip_tls_verify:
    description:
      - Whether to accept any TLS certificate of the git server.
    type: bool
  proxy_direct:
    description:
      - Whether to connect directly although the worker has a proxy.
    type: bool
  proxy_credential:
    description:
      - The proxy credential. An empty text removes it.
    type: str
  ca_credential:
    description:
      - The CA credential for the git server's certificate. An empty text removes it.
    type: str
  sync_timeout_seconds:
    description:
      - How many seconds a sync may take. 0 is no limit.
    type: int
  install_requirements:
    description:
      - Whether to install the collections and roles of its requirements files.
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
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: A project from a private repository
  glodrik.platform.project:
    organization: Platform
    team: Linux
    name: Linux playbooks
    url: https://git.example.com/linux/playbooks.git
    branch: main
    credential: GitLab token
    update_on_launch: true
    update_cache_seconds: 60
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
    def prepare(existing, wanted, secrets):
        module.need(existing, "path" if module.params["kind"] == "local" else "url")

    return module.manage_owned("project", prepare)


def main():
    module = GlodrikModule(
        argument_spec={
            **OWNER,
            "description": {"type": "str"},
            "kind": {"type": "str", "choices": ["git", "local"]},
            "url": {"type": "str"},
            "branch": {"type": "str"},
            "path": {"type": "str"},
            "credential": {"type": "str"},
            "update_on_launch": {"type": "bool"},
            "update_cache_seconds": {"type": "int"},
            "allow_branch_override": {"type": "bool"},
            "sync_on_push": {"type": "bool"},
            "track_submodules": {"type": "bool"},
            "lfs": {"type": "bool"},
            "skip_tls_verify": {"type": "bool"},
            "proxy_direct": {"type": "bool"},
            "proxy_credential": {"type": "str"},
            "ca_credential": {"type": "str"},
            "sync_timeout_seconds": {"type": "int"},
            "install_requirements": {"type": "bool"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
