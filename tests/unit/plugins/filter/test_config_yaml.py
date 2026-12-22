# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest
import yaml
from ansible.errors import AnsibleFilterError
from ansible_collections.glodrik.platform.plugins.filter.config_yaml import config_yaml


class Unsafe(str):
    pass


class Loader(yaml.SafeLoader):
    pass


Loader.add_constructor("!unsafe", lambda loader, node: Unsafe(loader.construct_scalar(node)))


def test_marks_text_with_templates_unsafe():
    config = {
        "templates": [
            {
                "name": "Configure new servers",
                "host_requests": {"match": [{"field": "san_dns", "value": "{{ glodrik_fqdn }}"}]},
                "extra_vars": {"motd": "{% if x %}y{% endif %}", "plain": "no template", "port": 22, "on": True},
            }
        ]
    }
    text = config_yaml(config)
    assert text.startswith("---\n") and text.endswith("...\n")
    assert "value: !unsafe '{{ glodrik_fqdn }}'" in text
    back = yaml.load(text, Loader=Loader)  # noqa: S506 - SafeLoader with one more tag
    assert back == config
    template = back["templates"][0]
    assert isinstance(template["host_requests"]["match"][0]["value"], Unsafe)
    assert isinstance(template["extra_vars"]["motd"], Unsafe)
    assert not isinstance(template["extra_vars"]["plain"], Unsafe)


def test_writes_lists_indented_and_text_with_lines_as_a_block():
    text = config_yaml({"credentials": [{"name": "CA", "certificates": "-----BEGIN\nabc\n-----END\n"}]})
    assert "credentials:\n  - name: CA\n    certificates: |\n      -----BEGIN\n" in text


def test_takes_subclasses_of_python_types():
    class Tagged(str):
        pass

    assert "name: web1" in config_yaml({"inventory_hosts": [{"name": Tagged("web1")}]})


def test_needs_a_dict():
    with pytest.raises(AnsibleFilterError):
        config_yaml(["templates"])
