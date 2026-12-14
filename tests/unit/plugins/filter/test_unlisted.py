# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest
from ansible.errors import AnsibleFilterError
from ansible_collections.glodrik.platform.plugins.filter.unlisted import unlisted
from ansible_collections.glodrik.platform.plugins.module_utils.kinds import CONFIG


def config(**lists):
    lists = {kind: [{"organization": "O", **x} for x in entries] for kind, entries in lists.items()}
    empty = {kind: [] for kind in CONFIG}
    return {**empty, **lists, "absent": dict(empty)}


def test_names_what_is_not_in_the_configuration():
    wanted = config(projects=[{"name": "P", "team": "A"}])
    existing = {"projects": [{"name": "P", "team": "A"}, {"name": "P", "team": "B"}, {"name": "P"}]}
    found = unlisted(wanted, existing, "O", ["projects"])
    assert found["projects"] == [
        {"name": "P", "team": "B", "organization": "O"},
        {"name": "P", "organization": "O"},
    ]


def test_only_the_kinds_asked_for():
    wanted = config(projects=[{"name": "P"}])
    existing = {"projects": [], "templates": [{"name": "T", "team": "A"}]}
    assert unlisted(wanted, existing, "O", ["projects"])["templates"] == []


def test_refuses_to_remove_all():
    with pytest.raises(AnsibleFilterError, match="no projects"):
        unlisted(config(), {"projects": [{"name": "P"}]}, "O", ["projects"])


def test_folders_of_templates_are_wanted():
    wanted = config(templates=[{"name": "T", "team": "A", "folder": "X/Y"}])
    folders = [{"path": x, "team": "A"} for x in ("X", "X/Y", "Z", "Z/Z")]
    found = unlisted(wanted, {"folders": folders}, "O", ["folders"])["folders"]
    assert [x["path"] for x in found] == ["Z/Z", "Z"]


def test_absent_entries_are_always_removed():
    wanted = config()
    wanted["absent"]["projects"] = [{"name": "P", "organization": "O", "state": "absent"}]
    assert unlisted(wanted, {}, "O", [])["projects"] == wanted["absent"]["projects"]
