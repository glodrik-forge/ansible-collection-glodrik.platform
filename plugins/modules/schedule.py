#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: schedule
short_description: Manage schedules
version_added: "1.0.0"
description:
  - >-
    Creates, changes and removes schedules in Glodrik: of a template, or of the sync of a project, an inventory
    source or a remote source of the Library.
  - >-
    A schedule runs for the team that owns its target, or for the organization. What it chooses for a template's
    prompts must be the team's to use. Before Glodrik 0.3.0, it ran with the permissions of the user who changed it
    last.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of the organization it's in.
    type: str
    required: true
  team:
    description:
      - The name of the team that has the template, project, inventory or remote source.
      - Needed for a template.
    type: str
  name:
    description:
      - Its name. The module expects only one of this name for the same target.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used.
    type: str
  template:
    description:
      - The template it launches, with its folder, such as V(Servers/Patching/Update servers).
    type: str
  project:
    description:
      - The project it syncs.
    type: str
  inventory:
    description:
      - With O(inventory_source), that source's inventory. With O(template), the inventory to use instead of the
        template's.
    type: str
  inventory_source:
    description:
      - The inventory source it syncs.
    type: str
  remote_source:
    description:
      - The remote source of the Library it syncs.
    type: str
  description:
    description:
      - A description.
    type: str
  enabled:
    description:
      - Whether it runs. Glodrik takes V(true) for a new one.
    type: bool
  timezone:
    description:
      - The time zone of O(rule), such as V(Europe/Vienna). Needed for a new schedule.
    type: str
  rule:
    description:
      - When it runs. Needed for a new schedule.
      - P(glodrik.platform.from_rrule#filter) makes one from a schedule of AWX or Ansible Automation Platform.
    type: dict
    suboptions:
      frequency:
        description:
          - The unit.
        type: str
        required: true
        choices:
          - once
          - minutes
          - hours
          - days
          - weeks
          - months
      interval:
        description:
          - Every so many units.
        type: int
        default: 1
      start:
        description:
          - The first date and time, such as V(2027-01-01T03:00). Needed for V(once).
          - >-
            Without it, an existing schedule keeps its start, and a new one starts at the beginning of the day it's
            made on.
        type: str
      times:
        description:
          - >-
            For days, weeks and months: the times of the day, such as C(03:00). Without it, the time of
            the start.
        type: list
        elements: str
      weekdays:
        description:
          - >-
            For weeks: the days.
        type: list
        elements: str
        choices:
          - mon
          - tue
          - wed
          - thu
          - fri
          - sat
          - sun
      monthdays:
        description:
          - >-
            For months: the days of the month. V(-1) is the last.
        type: list
        elements: int
      weekdays_of_month:
        description:
          - >-
            For months: weekdays such as the first Monday.
        type: list
        elements: dict
        suboptions:
          nth:
            description:
              - The first to the fifth, or V(-1) for the last.
            type: int
            required: true
            choices:
              - 1
              - 2
              - 3
              - 4
              - 5
              - -1
          weekday:
            description:
              - The day.
            type: str
            required: true
            choices:
              - mon
              - tue
              - wed
              - thu
              - fri
              - sat
              - sun
      end:
        description:
          - The last date.
        type: str
  overlap:
    description:
      - >-
        What happens if the run before isn't finished: V(skip) the new one or V(run) it anyway.
    type: str
    choices:
      - skip
      - run
  limit:
    description:
      - The limit to use instead of the template's, if it prompts for it. An empty text goes back to the template's.
    type: str
  extra_vars:
    description:
      - Extra variables, if the template prompts for them.
    type: dict
  survey:
    description:
      - The answers to the template's survey, by variable.
    type: dict
  credential:
    description:
      - The machine credential to use instead of the template's.
    type: str
  vault_credentials:
    description:
      - The vault credentials to use instead of the template's.
    type: list
    elements: str
  application_credentials:
    description:
      - The application credentials to use instead of the template's.
    type: list
    elements: str
  execution_environment:
    description:
      - The execution environment to use instead of the template's.
    type: str
  branch:
    description:
      - The branch to use instead of the template's.
    type: str
  job_type:
    description:
      - V(run) or V(check) instead of the template's job type.
    type: str
    choices:
      - run
      - check
  job_tags:
    description:
      - The tags to run instead of the template's.
    type: list
    elements: str
  skip_tags:
    description:
      - The tags to skip instead of the template's.
    type: list
    elements: str
  diff_mode:
    description:
      - Whether tasks show what they change, instead of the template's setting.
    type: bool
  verbosity:
    description:
      - The verbosity, V(0) to V(5), instead of the template's.
    type: int
    choices: [0, 1, 2, 3, 4, 5]
  forks:
    description:
      - The forks instead of the template's.
    type: int
  timeout_seconds:
    description:
      - How many seconds the job may run instead of the template's timeout. V(0) is no limit.
    type: int
  start_at_task:
    description:
      - The task to start at instead of the template's.
    type: str
  state:
    description:
      - Whether it should exist.
    type: str
    default: present
    choices:
      - present
      - absent
extends_documentation_fragment:
  - glodrik.platform.connection
  - glodrik.platform.secrets
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: Patch on the first Sunday of the month
  glodrik.platform.schedule:
    organization: Platform
    team: Linux
    template: Servers/Patching/Update servers
    name: Monthly patching
    timezone: Europe/Vienna
    rule:
      frequency: months
      start: "2027-01-03T03:00"
      weekdays_of_month:
        - nth: 1
          weekday: sun

- name: Sync a project every hour
  glodrik.platform.schedule:
    organization: Platform
    project: Linux playbooks
    name: Every hour
    timezone: UTC
    rule:
      frequency: hours
      start: "2027-01-01T00:00"
"""

RETURN = r"""
id:
  description: The ID.
  returned: when it exists, or existed before it was removed
  type: str
object:
  description: It as Glodrik's API returns it. In check mode, as it would be.
  returned: when O(state=present)
  type: dict
"""

from datetime import date

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import stripped
from ansible_collections.glodrik.platform.plugins.module_utils.module import SECRETS, GlodrikModule, Planned


def target_of(module, org, team):
    """(the field that names the target, its ID)"""
    p = module.params
    if p["template"]:
        if not p["team"]:
            module.fail("team is required for a template")
        found = module.template(p["template"], team)
        if found is None and p["state"] == "present":
            return "template_id", module.missing("template", p["template"])
        return "template_id", found and found["id"]
    if p["project"]:
        return "project_id", module.container("project", p["project"], org, team)
    if p["remote_source"]:
        return "remote_source_id", module.container("remote_source", p["remote_source"], org, team)
    if not p["inventory"]:
        module.fail("inventory is required for an inventory source")
    inventory = module.container("inventory", p["inventory"], org, team)
    if inventory is None or isinstance(inventory, Planned):
        return "inventory_source_id", inventory
    sources = module.objects("inventory_source", f"/inventories/{inventory}/sources")
    found = next((x["id"] for x in sources if x["name"] == p["inventory_source"]), None)
    if found is None and p["state"] == "present":
        found = module.missing("inventory source", p["inventory_source"])
    return "inventory_source_id", found


def clock(value):
    """A time of the day. YAML reads 15:30 without quotes as a number, the minutes since midnight."""
    return f"{int(value) // 60:02}:{int(value) % 60:02}" if value.isdigit() else value


def work(module):
    p = module.params
    org, team = module.place()
    field, target = target_of(module, org, team)
    if target is None:
        return None
    all_of_it = [] if isinstance(org, Planned) else [x for x in module.objects("schedule") if x[field] == target]

    def named(name):
        found = [x for x in all_of_it if x["name"] == name]
        if len(found) > 1:
            module.fail(f"{len(found)} schedules of the same target are named {name!r}: rename or remove one")
        return found[0] if found else None

    existing = named(p["name"])
    if p["state"] == "absent":
        return module.ensure("schedule", existing, {})
    name = p["new_name"] or p["name"]
    existing = existing or named(name)
    module.need(existing, "timezone", "rule")
    if existing is None and not (p["timezone"] and p["rule"]):
        return {"changed": True}  # only in check mode: need() has warned
    wanted = module.values("schedule")[0]
    if "rule" in wanted:
        if wanted["rule"].get("times"):
            wanted["rule"]["times"] = [clock(x) for x in wanted["rule"]["times"]]
        if not wanted["rule"].get("start"):
            if wanted["rule"]["frequency"] == "once":
                module.fail("rule: a schedule that runs once needs start")
            wanted["rule"]["start"] = existing["rule"]["start"] if existing else f"{date.today()}T00:00"
        zone = p["timezone"] or existing["timezone"]
        answer = module.client.post("/schedules/preview", {"timezone": zone, "rule": stripped(wanted["rule"])})
        if answer["error"]:
            module.fail(f"rule: {answer['error']}")
        wanted["rule"] = answer["rule"]
    secrets = {}
    if p["template"]:
        choices = module.values("choices", org, team)[0]
        if choices and (existing is None or stripped(existing["choices"]) != choices):
            wanted["choices"] = choices
        if p["survey"] is not None:
            hidden = set(existing["secret_var_names"]) if existing else set()
            plain = {k: v for k, v in p["survey"].items() if k not in hidden}
            if existing is None or existing["survey"] != plain or hidden & p["survey"].keys():
                # Answers may be secret: none are shown.
                secrets["survey"] = p["survey"]
                if existing is not None:
                    existing["has_survey"] = existing["survey"] == plain
    if existing is not None and existing["name"] != name:
        wanted["name"] = name
    create = {"name": name, field: target}
    return module.ensure("schedule", existing, wanted, secrets, create, flags={"survey": "has_survey"})


def main():
    module = GlodrikModule(
        argument_spec={
            **SECRETS,
            "organization": {"type": "str", "required": True},
            "team": {"type": "str"},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "template": {"type": "str"},
            "project": {"type": "str"},
            "inventory": {"type": "str"},
            "inventory_source": {"type": "str"},
            "remote_source": {"type": "str"},
            "description": {"type": "str"},
            "enabled": {"type": "bool"},
            "timezone": {"type": "str"},
            "rule": {
                "type": "dict",
                "options": {
                    "frequency": {
                        "type": "str",
                        "required": True,
                        "choices": ["once", "minutes", "hours", "days", "weeks", "months"],
                    },
                    "interval": {"type": "int", "default": 1},
                    "start": {"type": "str"},
                    "times": {"type": "list", "elements": "str"},
                    "weekdays": {
                        "type": "list",
                        "elements": "str",
                        "choices": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
                    },
                    "monthdays": {"type": "list", "elements": "int"},
                    "weekdays_of_month": {
                        "type": "list",
                        "elements": "dict",
                        "options": {
                            "nth": {"type": "int", "required": True, "choices": [1, 2, 3, 4, 5, -1]},
                            "weekday": {
                                "type": "str",
                                "required": True,
                                "choices": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
                            },
                        },
                    },
                    "end": {"type": "str"},
                },
            },
            "overlap": {"type": "str", "choices": ["skip", "run"]},
            "limit": {"type": "str"},
            "extra_vars": {"type": "dict"},
            "survey": {"type": "dict"},
            "credential": {"type": "str"},
            "vault_credentials": {"type": "list", "elements": "str"},
            "application_credentials": {"type": "list", "elements": "str"},
            "execution_environment": {"type": "str"},
            "branch": {"type": "str"},
            "job_type": {"type": "str", "choices": ["run", "check"]},
            "job_tags": {"type": "list", "elements": "str"},
            "skip_tags": {"type": "list", "elements": "str"},
            "diff_mode": {"type": "bool"},
            "verbosity": {"type": "int", "choices": [0, 1, 2, 3, 4, 5]},
            "forks": {"type": "int"},
            "timeout_seconds": {"type": "int"},
            "start_at_task": {"type": "str"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
        mutually_exclusive=[("template", "project", "inventory_source", "remote_source")],
        required_one_of=[("template", "project", "inventory_source", "remote_source")],
    )
    module.run(work)


if __name__ == "__main__":
    main()
