# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
name: config
short_description: Read Glodrik's configuration from directories
version_added: "1.0.0"
description:
  - Reads all YAML files in the directories and below them, and puts their lists together.
  - A file has a list for each kind of object, such as C(projects) and C(templates). It can have any of them, so a
    repository can keep each template in a file of its own.
  - The entries have the options of the kind's module, and C(settings) has those of
    M(glodrik.platform.settings). It fails for an option that the module doesn't have.
  - With C(defaults), a file sets options for all entries of a kind in the same file.
  - The files may use variables and values encrypted with Ansible Vault. Ansible evaluates templates in them when it
    configures Glodrik. Mark those that a playbook should evaluate later as C(!unsafe), such as in a host's variables.
  - The kinds are C(organizations), C(users), C(zones), C(teams), C(user_groups), C(credentials),
    C(execution_environments), C(gateways), C(notifiers), C(namespaces), C(library_files), C(remote_sources),
    C(projects), C(inventories), C(inventory_hosts), C(inventory_groups), C(inventory_sources), C(folders),
    C(templates), C(schedules), C(webhook_secrets), C(notification_subscriptions) and C(grants).
author:
  - René Koch (@scrat14)
options:
  _terms:
    description:
      - The directories. A relative path is searched for next to the playbook.
    type: list
    elements: str
  config:
    description:
      - Lists to put before those of the files, such as a role's variables.
    type: dict
    default: {}
  organization:
    description:
      - The organization of entries without one.
    type: str
  team:
    description:
      - The team of entries without one. An entry with an empty text belongs to the organization.
    type: str
"""

EXAMPLES = r"""
# glodrik_config/patching.yml:
#
# defaults:
#   templates:
#     project: Linux playbooks
#     inventory: Linux servers
#     limit: all
# templates:
#   - name: Update servers
#     playbook: patching/update.yml
#   - name: Restart servers
#     playbook: patching/restart.yml
- name: Show the templates of a repository
  ansible.builtin.debug:
    msg: "{{ lookup('glodrik.platform.config', 'glodrik_config', organization='Platform', team='Linux').templates }}"
"""

RETURN = r"""
_raw:
  description:
    - One dict with C(settings) and a list for each kind. Entries with C(state=absent) are in the lists of its key
      C(absent).
  type: list
  elements: dict
"""

from functools import cache
from importlib import import_module
from inspect import signature
from pathlib import Path

import yaml
from ansible.errors import AnsibleLookupError
from ansible.parsing.plugin_docs import read_docstring
from ansible.plugins.lookup import LookupBase
from ansible_collections.glodrik.platform.plugins.module_utils.kinds import CONFIG, NO_ORGANIZATION, NO_TEAM, identity

FRAGMENT = "glodrik.platform."
# The modules whose names aren't the singular of their list's.
MODULES = {
    "settings": "settings",
    "inventories": "inventory",
    "namespaces": "library_namespace",
    "library_files": "library_publish",
    "remote_sources": "library_remote_source",
}


@cache
def options(kind):
    """The options of a kind's module, but those of the connection."""
    name = MODULES.get(kind, kind[:-1])
    doc = read_docstring(str(Path(__file__).parents[1] / "modules" / f"{name}.py"), verbose=False)["doc"]
    found = set(doc["options"])
    for fragment in doc["extends_documentation_fragment"]:
        if fragment != FRAGMENT + "connection":
            module = import_module(f"ansible_collections.{FRAGMENT}plugins.doc_fragments.{fragment.split('.')[-1]}")
            found |= set(yaml.safe_load(module.ModuleDocFragment.DOCUMENTATION)["options"])
    return frozenset(found)


class LookupModule(LookupBase):
    def run(self, terms, variables=None, **kwargs):
        self.set_options(var_options=variables, direct=kwargs)
        self._templar.available_variables = variables or {}
        self._found = {kind: {} for kind in CONFIG}
        self._settings = {}
        self._add(self.get_option("config"), "the variables")
        for term in self._flatten(terms):
            directory = self._directory(term, variables)
            for path in sorted(x for x in directory.rglob("*") if x.suffix in (".yml", ".yaml") and x.is_file()):
                self._add(self._load(path), path)
        result = {kind: [] for kind in CONFIG}
        result["settings"] = self._settings
        result["absent"] = {kind: [] for kind in CONFIG}
        for kind, entries in self._found.items():
            for entry, _unused in entries.values():
                place = result["absent"] if entry.get("state") == "absent" else result
                place[kind].append(entry)
        return [result]

    def _load(self, path):
        # ansible-core 2.19 and later only evaluates templates from a source that is trusted.
        trust = "trusted_as_template"
        known = signature(self._loader.load_from_file).parameters
        data = self._loader.load_from_file(str(path), **({trust: True} if trust in known else {}))
        return self._templar.template(data)

    def _directory(self, term, variables):
        path = Path(term)
        if not path.is_absolute():
            path = Path((variables or {}).get("playbook_dir") or self._loader.get_basedir()) / path
        if not path.is_dir():
            raise AnsibleLookupError(f"directory not found: {path}")
        return path

    def _add(self, data, source):
        if data is None:
            return
        if not isinstance(data, dict):
            raise AnsibleLookupError(f"{source}: must have a list for each kind, such as templates")
        defaults = data.get("defaults") or {}
        self._check({*data, *defaults}, {"defaults", "settings", *CONFIG}, source)
        settings = data.get("settings") or {}
        self._check(settings, options("settings"), f"{source}: settings")
        self._settings.update(settings)
        for kind in CONFIG:
            entries = data.get(kind) or []
            if not isinstance(entries, list) or not all(isinstance(x, dict) for x in entries):
                raise AnsibleLookupError(f"{source}: {kind} must be a list of dicts")
            for entry in entries:
                entry = self._complete(kind, {**(defaults.get(kind) or {}), **entry})
                self._check(entry, options(kind) | {"state"}, f"{source}: {kind}: {entry.get('name', '')}")
                key = identity(kind, entry)
                if key in self._found[kind]:
                    name = entry.get("name") or ", ".join(x for x in key if x)
                    raise AnsibleLookupError(
                        f"{source}: {kind}: {name} is there twice, also in {self._found[kind][key][1]}"
                    )
                self._found[kind][key] = entry, source

    def _check(self, given, known, source):
        unknown = sorted(str(x) for x in given if x not in known)
        if unknown:
            raise AnsibleLookupError(f"{source}: unknown: {', '.join(unknown)}. Known: {', '.join(sorted(known))}")

    def _complete(self, kind, entry):
        organization, team = self.get_option("organization"), self.get_option("team")
        if organization and kind not in NO_ORGANIZATION:
            entry.setdefault("organization", organization)
        if team and kind not in NO_TEAM:
            entry.setdefault("team", team)
        if "scope_type" in CONFIG[kind]:
            entry.setdefault("scope_type", "organization")
        if team and entry.get("scope_type", "organization") not in ("organization", "team"):
            entry.setdefault("scope_team", team)
        for key in ("team", "scope_team"):
            if entry.get(key) == "":
                del entry[key]
        return entry

    def _flatten(self, terms):
        return [y for x in terms for y in (x if isinstance(x, (list, tuple)) else [x])]
