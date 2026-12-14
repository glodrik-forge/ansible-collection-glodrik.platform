# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

from ansible.errors import AnsibleFilterError
from ansible_collections.glodrik.platform.plugins.module_utils.kinds import CONFIG, identity


def unlisted(config, existing, organization, kinds):
    """What to remove: the config's absent entries, and for these kinds what exists but isn't in the config."""
    out = {kind: list(entries) for kind, entries in config["absent"].items()}
    for kind in kinds:
        if kind not in CONFIG:
            raise AnsibleFilterError(f"unlisted: unknown kind {kind!r}")
        in_folders = [x for x in config["templates"] if x.get("folder")]
        if not (config[kind] or (kind == "folders" and in_folders)):
            raise AnsibleFilterError(
                f"unlisted: the configuration has no {kind}, so all of them would be removed. "
                "To remove the last ones, list them with state: absent"
            )
        known = {identity(kind, x) for x in [*config[kind], *config["absent"][kind]]}
        if kind == "folders":  # the folders above a folder or a template are wanted too
            paths = [(x, x["path"].strip("/").split("/")[:-1]) for x in config["folders"]]
            paths += [(x, x["folder"].strip("/").split("/")) for x in in_folders]
            for entry, names in paths:
                for n in range(1, len(names) + 1):
                    known.add(identity("folders", {**entry, "path": "/".join(names[:n])}))
        for entry in existing.get(kind, ()):
            if identity(kind, entry, organization) not in known:
                out[kind].append({**entry, "organization": organization})
    # What is in or behind others goes first.
    out["folders"].sort(key=lambda x: -x["path"].count("/"))
    out["gateways"].reverse()
    return out


class FilterModule:
    def filters(self):
        return {"unlisted": unlisted}
