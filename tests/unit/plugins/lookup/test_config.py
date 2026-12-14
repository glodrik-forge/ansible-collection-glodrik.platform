# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest
from ansible.errors import AnsibleError
from ansible.parsing.dataloader import DataLoader
from ansible.template import Templar
from ansible_collections.glodrik.platform.plugins.lookup import config as plugin
from ansible_collections.glodrik.platform.plugins.module_utils.kinds import CONFIG


@pytest.fixture
def read(tmp_path, monkeypatch):
    def run(*files, **options):
        for number, text in enumerate(files):
            path = tmp_path / str(number) / "file.yml"
            path.parent.mkdir()
            path.write_text(text)
        loader = DataLoader()
        variables = {"playbook_dir": str(tmp_path), "size": "large"}
        lookup = plugin.LookupModule(loader=loader, templar=Templar(loader=loader, variables=variables))
        given = {"config": {}, "organization": "O", "team": None, **options}
        monkeypatch.setattr(lookup, "set_options", lambda **_unused: None)
        monkeypatch.setattr(lookup, "get_option", given.get)
        return lookup.run(["."], variables)[0]

    return run


def test_merges_files_and_variables(read):
    found = read(
        "projects: [{name: A}]",
        "projects: [{name: B, organization: Other}]\nsettings: {date_format: iso}",
        config={"projects": [{"name": "V"}]},
    )
    assert found["projects"] == [
        {"name": "V", "organization": "O"},
        {"name": "A", "organization": "O"},
        {"name": "B", "organization": "Other"},
    ]
    assert found["settings"] == {"date_format": "iso"}


def test_defaults_are_those_of_the_file(read):
    found = read(
        "defaults: {templates: {project: P, limit: all}}\ntemplates: [{name: A}, {name: B, limit: web}]",
        "templates: [{name: C}]",
        team="T",
    )
    assert [(x["name"], x.get("project"), x.get("limit")) for x in found["templates"]] == [
        ("A", "P", "all"),
        ("B", "P", "web"),
        ("C", None, None),
    ]


def test_team(read):
    found = read(
        "projects: [{name: A}, {name: B, team: ''}]\n"
        "grants: [{group: G, role: viewer}, {group: G, role: use, scope_type: project, scope_name: A}]",
        team="T",
    )
    assert [x.get("team") for x in found["projects"]] == ["T", None]
    assert [x.get("scope_team") for x in found["grants"]] == [None, "T"]


def test_templates_in_files(read):
    found = read("templates: [{name: '{{ size }}', limit: !unsafe '{{ size }}'}]")
    assert found["templates"][0]["name"] == "large"
    assert found["templates"][0]["limit"] == "{{ size }}"


def test_absent(read):
    found = read("projects: [{name: A, state: absent}, {name: B}]")
    assert [x["name"] for x in found["projects"]] == ["B"]
    assert [x["name"] for x in found["absent"]["projects"]] == ["A"]


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("project: []", "unknown: project"),
        ("projects: [{name: A, scm_url: x}]", "projects: A: unknown: scm_url"),
        ("settings: {url: x}", "settings: unknown: url"),
        ("projects: {name: A}", "must be a list"),
        ("[]", "must have a list for each kind"),
        ("projects: [{name: A}, {name: A}]", "there twice"),
    ],
)
def test_mistakes(read, text, message):
    with pytest.raises(AnsibleError, match=message):
        read(text)


def test_every_kind_has_a_module():
    for kind in CONFIG:
        assert plugin.options(kind)
