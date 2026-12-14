#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: library_publish
short_description: Publish a collection or a role in the Library
version_added: "1.0.0"
description:
  - Uploads a collection's or a role's tarball to a namespace of Glodrik's Library. Nothing happens if the Library has
    the same file already.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the namespace's organization.
    type: str
    required: true
  path:
    description:
      - >-
        The tarball: what C(ansible-galaxy collection build) made, or for a role its directory as C(git archive)
        packs it.
    type: path
    required: true
  kind:
    description:
      - What the tarball is.
    type: str
    default: collection
    choices:
      - collection
      - role
  namespace:
    description:
      - The namespace. Needed for a role; a collection's is in its tarball.
    type: str
  name:
    description:
      - The role's name. Needed for a role.
    type: str
  version:
    description:
      - The role's version. Needed for a role.
    type: str
  wait:
    description:
      - Whether to wait until Glodrik has imported it. The task then fails if it can't be imported.
    type: bool
    default: true
  wait_timeout:
    description:
      - How many seconds to wait.
    type: int
    default: 300
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: Publish a collection
  glodrik.platform.library_publish:
    organization: Platform
    path: dist/linux-base-1.4.0.tar.gz

- name: Publish a role
  glodrik.platform.library_publish:
    organization: Platform
    kind: role
    namespace: linux
    name: chrony
    version: 2.1.0
    path: dist/chrony-2.1.0.tar.gz
"""

RETURN = r"""
id:
  description: The version's ID.
  returned: when it's in the Library
  type: str
version:
  description: The version as Glodrik's API returns it.
  returned: when it's in the Library
  type: dict
"""

import hashlib
import json
import posixpath
import tarfile
import time

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule, Planned


def collection_info(module, path):
    """The namespace and name in a collection's MANIFEST.json."""
    try:
        with tarfile.open(path, "r:*") as tar:
            for member in tar:
                if posixpath.normpath(member.name) == "MANIFEST.json":
                    info = json.load(tar.extractfile(member))["collection_info"]
                    return info["namespace"], info["name"], info["version"]
    except (OSError, tarfile.TarError, ValueError, KeyError, TypeError, AttributeError) as e:
        module.fail(f"{path} isn't a collection's tarball: {e}")
    return module.fail(f"{path} isn't a collection's tarball: it has no MANIFEST.json")


def work(module):
    p = module.params
    try:
        with open(p["path"], "rb") as f:
            data = f.read()
    except OSError as e:
        module.fail(f"path: {e}")
    if p["kind"] == "collection":
        namespace, name, version = collection_info(module, p["path"])
        if p["namespace"] and p["namespace"] != namespace:
            module.fail(f"the collection's namespace is {namespace}, not {p['namespace']}")
    else:
        namespace, name, version = p["namespace"], p["name"], p["version"]
    org = module.organization()
    ns = module.ref("namespace", namespace, org)
    found = None
    if not isinstance(ns, Planned):
        for x in module.client.get("/collections", namespace=ns, kind=p["kind"]):
            if x["name"] == name:
                versions = module.client.get(f"/collections/{x['id']}")["versions"]
                found = next((v for v in versions if v["version"] == version), None)
    if found is not None and found["sha256"] == hashlib.sha256(data).hexdigest() and found["state"] != "failed":
        made, changed = found, False
    elif module.check_mode:
        return {"changed": True}
    else:
        path, params = f"/namespaces/{ns}/upload", None
        if p["kind"] == "role":
            path, params = f"/namespaces/{ns}/roles", {"name": name, "version": version}
        made, status = module.client.request("POST", path, params=params, body=data, with_status=True)
        changed = status == 201
    started = time.monotonic()
    while p["wait"] and made["state"] == "importing" and not module.check_mode:
        if time.monotonic() - started >= p["wait_timeout"]:
            module.fail(f"{namespace}.{name} {version} isn't imported after {p['wait_timeout']} seconds", version=made)
        time.sleep(1)
        made = module.client.get(f"/collection-versions/{made['id']}")
    if made["state"] == "failed":
        module.fail(f"{namespace}.{name} {version} couldn't be imported: {made['import_error']}", version=made)
    return {"changed": changed, "id": made["id"], "version": made}


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "path": {"type": "path", "required": True},
            "kind": {"type": "str", "default": "collection", "choices": ["collection", "role"]},
            "namespace": {"type": "str"},
            "name": {"type": "str"},
            "version": {"type": "str"},
            "wait": {"type": "bool", "default": True},
            "wait_timeout": {"type": "int", "default": 300},
        },
        required_if=[("kind", "role", ("namespace", "name", "version"))],
    )
    module.run(work)


if __name__ == "__main__":
    main()
