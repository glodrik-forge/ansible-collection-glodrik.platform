#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: template
short_description: Manage templates
version_added: "1.0.0"
description:
  - Creates, changes and removes a team's templates in Glodrik.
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
      - The name of the team it belongs to.
    type: str
    required: true
  folder:
    description:
      - The path of its folder, such as V(Linux/Patching). Without it, the team's top level.
    type: str
  name:
    description:
      - Its name. A folder has only one template of this name.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used.
    type: str
  new_folder:
    description:
      - Moves it to this folder; an empty text to the team's top level.
    type: str
  description:
    description:
      - A description.
    type: str
  project:
    description:
      - The project with the playbook. Needed for a new template.
    type: str
  playbook:
    description:
      - The playbook's path in the project. Needed for a new template.
    type: str
  branch:
    description:
      - Another branch, tag or commit than the project's, if the project allows it. An empty text goes back to the
        project's.
    type: str
  inventory:
    description:
      - The inventory. Needed for a new template, unless O(prompts) has V(inventory).
      - >-
        An empty text removes it, if O(prompts) has V(inventory): each launch and schedule then chooses one (needs
        Glodrik 0.2.3 or later). Webhooks and host requests need it.
    type: str
  limit:
    description:
      - The hosts it runs on, as an Ansible limit; V(all) for every host. Needed for a new template.
    type: str
  credential:
    description:
      - The machine credential for hosts that get none from their host or group. An empty text removes it.
    type: str
  vault_credentials:
    description:
      - Its vault credentials.
    type: list
    elements: str
  application_credentials:
    description:
      - Credentials whose variables and files the job gets in its environment.
    type: list
    elements: str
  execution_environment:
    description:
      - Its execution environment. Without one, the team's or the organization's default is used. An empty text
        removes it.
    type: str
  prompts:
    description:
      - What a launch may choose instead of the template's settings.
    type: list
    elements: str
    choices:
      - inventory
      - credential
      - vault_credentials
      - application_credentials
      - execution_environment
      - branch
      - limit
      - extra_vars
      - job_type
      - job_tags
      - skip_tags
      - diff_mode
      - verbosity
      - forks
      - timeout_seconds
      - start_at_task
  delegate_hosts:
    description:
      - Hosts and groups outside the limit that tasks delegate to.
    type: list
    elements: str
  strict_scope:
    description:
      - Whether the job reaches only the hosts in the limit and O(delegate_hosts).
    type: bool
  allow_simultaneous:
    description:
      - Whether its jobs may run at the same time.
    type: bool
  fact_cache:
    description:
      - >-
        Whether its jobs get the facts that earlier jobs gathered and store what they gather (needs Glodrik 0.2.3 or
        later). Glodrik takes V(true) for a new template. How long jobs get facts is
        M(glodrik.platform.settings)'s O(glodrik.platform.settings#module:fact_cache_hours).
    type: bool
  webhook_enabled:
    description:
      - Whether other systems may launch it by webhook, with the secrets of M(glodrik.platform.webhook_secret). Its
        jobs then run for the template's team (needs Glodrik 0.2.3 or later).
    type: bool
  host_requests_enabled:
    description:
      - Whether hosts of its inventory may ask for a run on themselves, with their token or a client certificate.
        Their jobs run for the template's team (needs Glodrik 0.2.3 or later).
    type: bool
  host_requests:
    description:
      - How hosts prove who they are in their requests, and where their jobs connect to. Needs admin on the
        template; what's left out stays (needs Glodrik 0.2.3 or later).
      - The URL the hosts call is in the result's RV(host_requests).
    type: dict
    suboptions:
      auth:
        description:
          - V(token) is a token of the host's own, from M(glodrik.platform.inventory_host)'s
            O(glodrik.platform.inventory_host#module:host_request_token) or from a job of the template. V(certificate)
            is a client certificate that O(host_requests.ca) signed.
        type: str
        choices:
          - token
          - certificate
      ca:
        description:
          - The credential of kind C(ca) whose certificates sign the hosts' client certificates. An empty text
            removes it.
        type: str
      match:
        description:
          - For client certificates, what names the host. A certificate is accepted if one of the rules matches.
          - Glodrik starts with the C(san_dns) rule V({{ inventory_hostname }}).
        type: list
        elements: dict
        suboptions:
          field:
            description:
              - The certificate's field.
            type: str
            required: true
            choices:
              - san_dns
              - san_ip
              - subject_cn
          value:
            description:
              - The value the field must have, with the host's variables as C({{ name }}), such as
                V({{ glodrik_fqdn }}) or V({{ inventory_hostname }}.example.com).
              - Mark it C(!unsafe) or escape the braces, so that Ansible leaves them to Glodrik.
            type: str
            required: true
      reported_address:
        description:
          - Whether the job connects to the address the host reports in its request, else to the address the request
            came from, instead of the inventory's. For that job only.
        type: bool
  extra_vars:
    description:
      - Its extra variables. They replace all it has.
    type: dict
  survey:
    description:
      - >-
        Its survey: a dict with C(pages), as the survey editor shows it. An empty dict removes it.
      - P(glodrik.platform.from_aap_survey#filter) makes one from a survey of AWX or Ansible Automation Platform.
      - Defaults of password questions aren't part of it, see O(survey_password_defaults).
    type: dict
  survey_enabled:
    description:
      - Whether launches, schedules, webhooks and host requests ask its survey. Off, the survey stays as it is
        (needs Glodrik 0.2.3 or later).
    type: bool
  survey_password_defaults:
    description:
      - Defaults of the survey's password questions, by variable. A launch that leaves such a question empty gets
        its default (needs Glodrik 0.2.3 or later).
      - Glodrik stores them encrypted and never returns them. Those left out stay; an empty text removes one.
    type: dict
  timeout_seconds:
    description:
      - How many seconds a job may run. 0 is no limit.
    type: int
  job_type:
    description:
      - Whether a job changes the hosts (V(run)) or only shows what it would change (V(check), C(--check)).
    type: str
    choices:
      - run
      - check
  job_tags:
    description:
      - Runs only the tasks with these tags (C(--tags)). An empty list runs all.
    type: list
    elements: str
  skip_tags:
    description:
      - Skips the tasks with these tags (C(--skip-tags)).
    type: list
    elements: str
  diff_mode:
    description:
      - Whether tasks show what they change in files and templates (C(--diff)).
    type: bool
  verbosity:
    description:
      - How much the output shows, from V(0) to V(5) (C(-v) to C(-vvvvv)).
    type: int
    choices: [0, 1, 2, 3, 4, 5]
  forks:
    description:
      - How many hosts a job works on at the same time. V(0) is the project's C(ansible.cfg), else Ansible's 5.
    type: int
  start_at_task:
    description:
      - The name of the task to start at (C(--start-at-task)). An empty text starts at the first.
    type: str
  force_handlers:
    description:
      - Whether handlers run even on hosts where a task failed (C(--force-handlers)).
    type: bool
  become:
    description:
      - Whether every play becomes another user, such as root (C(--become)).
    type: bool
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
- name: A template that asks for the limit
  glodrik.platform.template:
    organization: Platform
    team: Linux
    folder: Servers/Patching
    name: Update servers
    project: Linux playbooks
    playbook: patching/update.yml
    inventory: Linux servers
    limit: all
    credential: Ansible SSH key
    prompts:
      - limit

- name: A template whose inventory each launch chooses
  glodrik.platform.template:
    organization: Platform
    team: Linux
    name: Reboot servers
    project: Linux playbooks
    playbook: reboot.yml
    limit: all
    prompts:
      - inventory

- name: A check run of the web servers' tasks that asks how verbose to be
  glodrik.platform.template:
    organization: Platform
    team: Linux
    name: Check web servers
    project: Linux playbooks
    playbook: site.yml
    inventory: Linux servers
    limit: web
    job_type: check
    job_tags:
      - nginx
      - certificates
    diff_mode: true
    prompts:
      - verbosity

- name: A template that hosts with a client certificate run on themselves
  glodrik.platform.template:
    organization: Platform
    team: Linux
    name: Configure new servers
    project: Linux playbooks
    playbook: site.yml
    inventory: Linux servers
    host_requests_enabled: true
    host_requests:
      auth: certificate
      ca: Server CA
      match:
        - field: san_dns
          value: !unsafe "{{ glodrik_fqdn }}"

- name: A template with a survey
  glodrik.platform.template:
    organization: Platform
    team: Linux
    name: Create a server
    project: Linux playbooks
    playbook: create.yml
    inventory: Linux servers
    limit: localhost
    survey:
      pages:
        - title: Server
          questions:
            - variable: server_size
              label: Size
              type: choice
              choices:
                - small
                - large
              default: small
            - variable: root_password
              label: Root password
              type: password
    survey_password_defaults:
      root_password: "{{ vault_root_password }}"
    update_secrets: false
"""

RETURN = r"""
host_requests:
  description: Its host request settings, and in C(url) the URL the hosts call.
  returned: when O(host_requests) is set
  type: dict
id:
  description: The ID.
  returned: when it exists, or existed before it was removed
  type: str
object:
  description: It as Glodrik's API returns it. In check mode, as it would be.
  returned: when O(state=present)
  type: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import HOST_REQUESTS, Field, same
from ansible_collections.glodrik.platform.plugins.module_utils.module import SECRET, SECRETS, GlodrikModule


def normal_survey(module, survey):
    """The survey as Glodrik stores it."""
    answer = module.client.post("/surveys/check", {"survey": survey})
    if answer["problems"]:
        problems = "; ".join(f"{x['path']}: {x['message']}" if x["path"] else x["message"] for x in answer["problems"])
        module.fail(f"survey: {problems}")
    return answer["survey"]


def work(module):
    p = module.params
    org, team = module.place()
    place = "/".join(x for x in (p["folder"] or "").split("/") if x)
    existing = module.template(f"{place}/{p['name']}", team)
    if p["state"] == "absent":
        return module.ensure("template", existing, {})
    moved = place if p["new_folder"] is None else p["new_folder"]
    target = p["new_name"] or p["name"]
    existing = existing or module.template(f"{moved}/{target}", team)
    chosen = "inventory" in (p["prompts"] or ())  # a launch chooses it: the template may have none
    module.need(existing, "project", "playbook", "limit", *(() if chosen else ("inventory",)))
    wanted = module.values("template", org, team)[0]
    if wanted.get("survey"):
        wanted["survey"] = normal_survey(module, wanted["survey"])
    folder = module.folder(moved, team)
    if existing is None:
        result = module.ensure("template", None, wanted, create={"team_id": team, "folder_id": folder, "name": target})
    else:
        if existing["name"] != target:
            wanted["name"] = target
        if existing["folder_id"] != folder:
            wanted["folder_id"] = folder
            if folder is None:
                wanted["team_id"] = team
        result = module.ensure("template", existing, wanted)
    if p["host_requests"] is not None:
        host_requests(module, result, org, team)
    if p["survey_password_defaults"]:
        password_defaults(module, result)
    return result


def password_defaults(module, result):
    """The defaults of the survey's password questions, which have their own endpoint and are never returned:
    with update_secrets false, only those not set yet are set."""
    made = result.get("object") or {}
    have = set(made.get("survey_password_defaults") or [])
    change = {}
    for variable, value in module.params["survey_password_defaults"].items():
        if value in (None, ""):
            if variable in have:
                change[variable] = None
        elif variable not in have or module.params["update_secrets"]:
            change[variable] = str(value)
    if not change:
        return
    if result["id"] and not module.check_mode:
        answer = module.client.patch(f"/templates/{result['id']}/survey/password-defaults", {"defaults": change})
        made["survey_password_defaults"] = answer["names"]
    result["changed"] = True
    diff = result.setdefault("diff", {"before": {}, "after": {}})
    diff["before"]["survey_password_defaults"] = {k: SECRET if k in have else None for k in change}
    diff["after"]["survey_password_defaults"] = {
        k: None if v is None else SECRET + (" (set again)" if k in have else "") for k, v in change.items()
    }


def host_requests(module, result, org, team):
    """The template's host request settings, which have their own endpoint (admin on the template)."""
    given = {k: v for k, v in module.params["host_requests"].items() if v is not None}
    path = result["id"] and f"/templates/{result['id']}/host-requests"
    current = module.client.get(path) if path else {**HOST_REQUESTS, "url": None}
    if current["ca_id"]:
        module.objects("credential", organization=org)  # its name, for the diff
    wanted = {}
    if "auth" in given:
        wanted["auth"] = given["auth"]
    if "ca" in given:
        wanted["ca_id"] = module.ref("credential", given["ca"], org, team) if given["ca"] else None
    if "match" in given:
        wanted["match"] = [{"field": x["field"], "value": x["value"]} for x in given["match"]]
    if "reported_address" in given:
        wanted["reported_address"] = given["reported_address"]
    change = {k: v for k, v in wanted.items() if not same(Field(), current.get(k), v)}
    result["host_requests"] = current
    if not change:
        return
    if path and not module.check_mode:
        result["host_requests"] = module.client.patch(path, change)
    else:
        result["host_requests"] = {**current, **change}
    result["changed"] = True
    diff = result.setdefault("diff", {"before": {}, "after": {}})
    before = module.shown({k: current.get(k) for k in change})
    diff["before"]["host_requests"] = before
    diff["after"]["host_requests"] = module.shown(change)


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str", "required": True},
            "folder": {"type": "str"},
            "name": {"type": "str", "required": True},
            "new_name": {"type": "str"},
            "new_folder": {"type": "str"},
            "description": {"type": "str"},
            "project": {"type": "str"},
            "playbook": {"type": "str"},
            "branch": {"type": "str"},
            "inventory": {"type": "str"},
            "limit": {"type": "str"},
            "credential": {"type": "str"},
            "vault_credentials": {"type": "list", "elements": "str"},
            "application_credentials": {"type": "list", "elements": "str"},
            "execution_environment": {"type": "str"},
            "prompts": {
                "type": "list",
                "elements": "str",
                "choices": [
                    "inventory",
                    "credential",
                    "vault_credentials",
                    "application_credentials",
                    "execution_environment",
                    "branch",
                    "limit",
                    "extra_vars",
                    "job_type",
                    "job_tags",
                    "skip_tags",
                    "diff_mode",
                    "verbosity",
                    "forks",
                    "timeout_seconds",
                    "start_at_task",
                ],
            },
            "delegate_hosts": {"type": "list", "elements": "str"},
            "strict_scope": {"type": "bool"},
            "allow_simultaneous": {"type": "bool"},
            "fact_cache": {"type": "bool"},
            "webhook_enabled": {"type": "bool"},
            "host_requests_enabled": {"type": "bool"},
            "host_requests": {
                "type": "dict",
                "options": {
                    "auth": {"type": "str", "choices": ["token", "certificate"]},
                    "ca": {"type": "str"},
                    "match": {
                        "type": "list",
                        "elements": "dict",
                        "options": {
                            "field": {"type": "str", "required": True, "choices": ["san_dns", "san_ip", "subject_cn"]},
                            "value": {"type": "str", "required": True},
                        },
                    },
                    "reported_address": {"type": "bool"},
                },
            },
            "extra_vars": {"type": "dict"},
            "survey": {"type": "dict"},
            "survey_enabled": {"type": "bool"},
            "survey_password_defaults": {"type": "dict", "no_log": True},
            **SECRETS,
            "timeout_seconds": {"type": "int"},
            "job_type": {"type": "str", "choices": ["run", "check"]},
            "job_tags": {"type": "list", "elements": "str"},
            "skip_tags": {"type": "list", "elements": "str"},
            "diff_mode": {"type": "bool"},
            "verbosity": {"type": "int", "choices": [0, 1, 2, 3, 4, 5]},
            "forks": {"type": "int"},
            "start_at_task": {"type": "str"},
            "force_handlers": {"type": "bool"},
            "become": {"type": "bool"},
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
