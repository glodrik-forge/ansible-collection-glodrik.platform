# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest
from ansible_collections.glodrik.platform.plugins.module_utils.kinds import Field, identity, same


@pytest.mark.parametrize(
    ("have", "want", "equal"),
    [
        (None, "", True),
        ([], None, True),
        (False, None, False),
        (0, None, False),
        (1, True, False),
        (["a", "b"], ["b", "a"], True),
        ("a", "b", False),
    ],
)
def test_same(have, want, equal):
    assert same(Field(), have, want) is equal


def test_same_in_order():
    assert not same(Field(ordered=True), ["a", "b"], ["b", "a"])


def test_identity():
    here = {"organization": "O", "team": "A", "name": "T", "folder": "/X/Y/"}
    assert identity("templates", here) == identity("templates", {**here, "folder": "X/Y"})
    assert identity("templates", here) != identity("templates", {**here, "folder": "X"})
    assert identity("grants", {"group": "G"}, "O") == identity(
        "grants", {"group": "G", "scope_type": "organization"}, "O"
    )
