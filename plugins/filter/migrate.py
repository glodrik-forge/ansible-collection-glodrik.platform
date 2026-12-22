# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
"""Filters that turn what AWX and Ansible Automation Platform have into what Glodrik takes."""

from __future__ import annotations

import re

from ansible.errors import AnsibleFilterError

TYPES = {"text", "textarea", "password", "integer", "float"}
CHOICES = {"multiplechoice": "choice", "multiselect": "multichoice"}
FREQUENCIES = {"MINUTELY": "minutes", "HOURLY": "hours", "DAILY": "days", "WEEKLY": "weeks", "MONTHLY": "months"}
WEEKDAYS = {"MO": "mon", "TU": "tue", "WE": "wed", "TH": "thu", "FR": "fri", "SA": "sat", "SU": "sun"}


def _lines(value):
    return [x for x in value.split("\n") if x] if isinstance(value, str) else list(value or [])


def from_aap_survey(spec):
    """An AWX survey_spec as a survey with one page."""
    if not spec or not spec.get("spec"):
        return {}
    questions = []
    for q in spec["spec"]:
        kind = q.get("type", "text")
        if kind not in TYPES and kind not in CHOICES:
            raise AnsibleFilterError(f"from_aap_survey: unknown type {kind!r} of question {q.get('question_name')!r}")
        out = {"variable": q["variable"], "label": q["question_name"], "type": CHOICES.get(kind, kind)}
        if q.get("question_description"):
            out["help"] = q["question_description"]
        out["required"] = bool(q.get("required", False))
        if kind in CHOICES:
            out["choices"] = _lines(q.get("choices"))
        default = q.get("default")
        if kind == "multiselect":
            default = _lines(default)
        elif kind in ("integer", "float") and isinstance(default, str) and default.strip():
            default = int(default) if kind == "integer" else float(default)
        # A password's default isn't part of Glodrik's survey (the template's survey_password_defaults), and AWX
        # returns it encrypted anyway.
        if default not in (None, "", []) and kind != "password":
            out["default"] = default
        if kind not in CHOICES:
            # AWX has these limits on every question it saved, also where they mean nothing.
            for key in ("min", "max"):
                if q.get(key) not in (None, ""):
                    out[key] = q[key]
        questions.append(out)
    page = {"title": spec.get("name") or "Survey", "questions": questions}
    if spec.get("description"):
        page["description"] = spec["description"]
    return {"pages": [page]}


def from_rrule(rrule):
    """An AWX schedule's rrule as {"timezone": …, "rule": …}."""

    def refuse(why):
        raise AnsibleFilterError(f"from_rrule: {why}: {rrule}")

    start = re.search(r"DTSTART(?:;TZID=([^:;\s]+))?:(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d)\d\d(Z?)", rrule)
    rules = re.findall(r"(?<![A-Z])RRULE:(\S+)", rrule)
    if start is None or len(rules) != 1 or "EXRULE" in rrule or "EXDATE" in rrule or "RDATE" in rrule:
        refuse("only a DTSTART and one RRULE can be converted")
    zone, year, month, day, hour, minute, utc = start.groups()
    if not zone and not utc:
        refuse("DTSTART has no time zone")
    parts = dict(x.split("=", 1) for x in rules[0].rstrip(";").split(";"))
    parts.pop("WKST", None)
    rule = {"start": f"{year}-{month}-{day}T{hour}:{minute}"}
    count = parts.pop("COUNT", None)
    frequency = parts.pop("FREQ", "")
    if frequency not in FREQUENCIES:
        refuse(f"{frequency or 'no'} frequency")
    rule["interval"] = int(parts.pop("INTERVAL", 1))
    if count == "1":
        return {"timezone": zone or "UTC", "rule": {"frequency": "once", "start": rule["start"]}}
    if count is not None:
        refuse("COUNT has no counterpart, set an end date")
    rule["frequency"] = FREQUENCIES[frequency]
    until = parts.pop("UNTIL", None)
    if until:
        rule["end"] = f"{until[:4]}-{until[4:6]}-{until[6:8]}"
    hours, minutes = parts.pop("BYHOUR", None), parts.pop("BYMINUTE", None)
    if hours or minutes:
        if frequency in ("MINUTELY", "HOURLY"):
            refuse("BYHOUR and BYMINUTE only for days, weeks and months")
        rule["times"] = sorted(
            f"{int(h):02}:{int(m):02}" for h in (hours or hour).split(",") for m in (minutes or minute).split(",")
        )
    days, position = parts.pop("BYDAY", None), parts.pop("BYSETPOS", None)
    if days:
        found = [re.fullmatch(r"([+-]?\d+)?([A-Z]{2})", x) for x in days.split(",")]
        if not all(found) or any(x[2] not in WEEKDAYS for x in found):
            refuse(f"BYDAY={days}")
        if frequency == "MONTHLY":
            if position and len(found) > 1:
                refuse("BYSETPOS with several days")
            rule["weekdays_of_month"] = [{"nth": int(x[1] or position or 0), "weekday": WEEKDAYS[x[2]]} for x in found]
            if any(x["nth"] not in (1, 2, 3, 4, 5, -1) for x in rule["weekdays_of_month"]):
                refuse(f"BYDAY={days}")
        elif frequency in ("WEEKLY", "DAILY") and not any(x[1] for x in found) and rule["interval"] >= 1:
            if frequency == "DAILY" and rule["interval"] != 1:
                refuse("BYDAY with an interval of days")
            rule["frequency"] = "weeks"
            rule["weekdays"] = [WEEKDAYS[x[2]] for x in found]
        else:
            refuse(f"BYDAY={days}")
    elif position:
        refuse("BYSETPOS without BYDAY")
    monthdays = parts.pop("BYMONTHDAY", None)
    if monthdays:
        if frequency != "MONTHLY":
            refuse("BYMONTHDAY only for months")
        rule["monthdays"] = [int(x) for x in monthdays.split(",")]
    if parts:
        refuse(f"{', '.join(sorted(parts))} can't be converted")
    return {"timezone": zone or "UTC", "rule": rule}


class FilterModule:
    def filters(self):
        return {"from_aap_survey": from_aap_survey, "from_rrule": from_rrule}
