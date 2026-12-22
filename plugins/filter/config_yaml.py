# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence

import yaml
from ansible.errors import AnsibleFilterError

TEMPLATE_RE = re.compile(r"\{\{|\{%|\{#")


class _Dumper(yaml.SafeDumper):
    """Text with a template gets !unsafe, so that the config lookup leaves it to Glodrik or the playbook."""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)  # lists indented below their key, as yamllint wants


def _text(dumper, value):
    if TEMPLATE_RE.search(value):
        return dumper.represent_scalar("!unsafe", value, style="'")
    if "\n" in value:
        return dumper.represent_scalar("tag:yaml.org,2002:str", value, style="|")
    return dumper.represent_str(value)


_Dumper.add_representer(str, _text)


def _plain(value):
    """Ansible's own types as Python's: they may come with tags of Ansible's."""
    if isinstance(value, Mapping):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return [_plain(x) for x in value]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return float(value)
    if isinstance(value, str):
        return str(value)
    raise AnsibleFilterError(f"config_yaml: can't write a {type(value).__name__}")


def config_yaml(config):
    """A configuration as YAML for the config lookup."""
    if not isinstance(config, Mapping):
        raise AnsibleFilterError("config_yaml: needs a dict, such as the export's config")
    text = yaml.dump(_plain(config), Dumper=_Dumper, indent=2, sort_keys=False, allow_unicode=True, width=120)
    return f"---\n{text}...\n"


class FilterModule:
    def filters(self):
        return {"config_yaml": config_yaml}
