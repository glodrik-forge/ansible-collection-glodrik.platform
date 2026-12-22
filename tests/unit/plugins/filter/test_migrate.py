# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import pytest
from ansible.errors import AnsibleFilterError
from ansible_collections.glodrik.platform.plugins.filter.migrate import from_aap_survey, from_rrule

START = "DTSTART;TZID=Europe/Vienna:20270103T030000 RRULE:"


@pytest.mark.parametrize(
    ("rrule", "rule"),
    [
        ("FREQ=DAILY;INTERVAL=1;COUNT=1", {"frequency": "once"}),
        ("FREQ=MINUTELY;INTERVAL=15", {"frequency": "minutes", "interval": 15}),
        ("FREQ=WEEKLY;INTERVAL=1;BYDAY=MO,FR", {"frequency": "weeks", "interval": 1, "weekdays": ["mon", "fri"]}),
        ("FREQ=DAILY;INTERVAL=1;BYDAY=MO", {"frequency": "weeks", "interval": 1, "weekdays": ["mon"]}),
        ("FREQ=MONTHLY;INTERVAL=1;BYMONTHDAY=1,15", {"frequency": "months", "interval": 1, "monthdays": [1, 15]}),
        (
            "FREQ=MONTHLY;INTERVAL=1;BYDAY=SU;BYSETPOS=-1",
            {"frequency": "months", "interval": 1, "weekdays_of_month": [{"nth": -1, "weekday": "sun"}]},
        ),
        (
            "FREQ=MONTHLY;INTERVAL=1;BYDAY=2TU",
            {"frequency": "months", "interval": 1, "weekdays_of_month": [{"nth": 2, "weekday": "tue"}]},
        ),
        ("FREQ=DAILY;INTERVAL=2;UNTIL=20271231T225900Z", {"frequency": "days", "interval": 2, "end": "2027-12-31"}),
        (
            "FREQ=DAILY;INTERVAL=1;BYHOUR=18,6;BYMINUTE=30",
            {"frequency": "days", "interval": 1, "times": ["06:30", "18:30"]},
        ),
    ],
)
def test_from_rrule(rrule, rule):
    assert from_rrule(START + rrule) == {"timezone": "Europe/Vienna", "rule": {"start": "2027-01-03T03:00", **rule}}


def test_from_rrule_utc():
    assert from_rrule("DTSTART:20270103T030000Z RRULE:FREQ=HOURLY;INTERVAL=1")["timezone"] == "UTC"


@pytest.mark.parametrize(
    "rrule",
    [
        START + "FREQ=YEARLY;INTERVAL=1",
        START + "FREQ=DAILY;INTERVAL=1;COUNT=5",
        START + "FREQ=MONTHLY;INTERVAL=1;BYDAY=MO,TU;BYSETPOS=1",
        START + "FREQ=DAILY;INTERVAL=1;BYMONTH=3",
        START + "FREQ=DAILY;INTERVAL=1 EXRULE:FREQ=WEEKLY;INTERVAL=1;BYDAY=SU",
        "DTSTART:20270103T030000 RRULE:FREQ=DAILY;INTERVAL=1",
        "RRULE:FREQ=DAILY;INTERVAL=1",
    ],
)
def test_from_rrule_refuses_what_glodrik_cannot_do(rrule):
    with pytest.raises(AnsibleFilterError):
        from_rrule(rrule)


def question(**more):
    return {"question_name": "Q", "variable": "q", "type": "text", "min": 0, "max": 1024, "default": "", **more}


def converted(**more):
    return from_aap_survey({"name": "", "spec": [question(**more)]})["pages"][0]["questions"][0]


def test_from_aap_survey():
    survey = from_aap_survey({"name": "S", "description": "D", "spec": [question(required=True)]})
    assert survey["pages"][0]["title"] == "S"
    assert survey["pages"][0]["description"] == "D"
    expected = {"variable": "q", "label": "Q", "type": "text", "required": True, "min": 0, "max": 1024}
    assert survey["pages"][0]["questions"] == [expected]


def test_from_aap_survey_types():
    assert converted(type="integer", default="5")["default"] == 5
    assert converted(type="float", default="0.5")["default"] == 0.5
    assert "default" not in converted(type="password", default="$encrypted$")
    assert "default" not in converted(type="password", default="plain")  # set apart: survey_password_defaults
    choice = converted(type="multiplechoice", choices="a\nb", default="a")
    assert (choice["type"], choice["choices"], choice["default"]) == ("choice", ["a", "b"], "a")
    assert "max" not in choice
    assert converted(type="multiselect", choices=["a", "b"], default="a\nb")["default"] == ["a", "b"]


def test_from_aap_survey_empty_and_unknown():
    assert from_aap_survey({}) == {}
    with pytest.raises(AnsibleFilterError):
        converted(type="new")
