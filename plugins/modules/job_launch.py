#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: job_launch
short_description: Launch a template, or a job again
version_added: "1.0.0"
description:
  - Launches a template in Glodrik and waits for the job.
  - >-
    With O(relaunch), launches a finished job's template again, with the job's choices, on all its hosts or only on
    those that failed (needs Glodrik 0.3.0 or later).
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of its organization.
      - Required with O(template).
    type: str
  team:
    description:
      - The name of the team it belongs to.
      - Required with O(template).
    type: str
  template:
    description:
      - The template with its folder, such as V(Servers/Patching/Update servers).
      - One of O(template) and O(relaunch) is required.
    type: str
  relaunch:
    description:
      - The ID of a job to launch again, such as RV(id) of an earlier task. The new job has the same limit, extra
        variables, survey answers and other choices, so the options for them only go with O(template).
    type: str
  relaunch_hosts:
    description:
      - With O(relaunch), V(all) of the job's hosts, or only those that V(failed) or were unreachable. The job must
        have finished. Nothing happens if no host failed.
    type: str
    choices:
      - all
      - failed
    default: all
  relaunch_revision:
    description:
      - With O(relaunch), the job's own commit (V(same)), or what a launch would run now (V(latest)).
    type: str
    choices:
      - same
      - latest
    default: same
  limit:
    description:
      - The limit to use instead of the template's, if it prompts for it.
    type: str
  extra_vars:
    description:
      - Extra variables, if the template prompts for them.
    type: dict
  survey:
    description:
      - The answers to the template's survey, by variable.
    type: dict
  inventory:
    description:
      - The inventory to use instead of the template's, if it prompts for it.
    type: str
  credential:
    description:
      - The machine credential to use instead of the template's, if it prompts for it.
    type: str
  vault_credentials:
    description:
      - The vault credentials to use instead of the template's, if it prompts for them.
    type: list
    elements: str
  application_credentials:
    description:
      - The application credentials to use instead of the template's, if it prompts for them.
    type: list
    elements: str
  execution_environment:
    description:
      - The execution environment to use instead of the template's, if it prompts for it.
    type: str
  branch:
    description:
      - The branch to use instead of the template's, if it prompts for it.
    type: str
  job_type:
    description:
      - V(run) or V(check) instead of the template's job type, if it prompts for it.
    type: str
    choices:
      - run
      - check
  job_tags:
    description:
      - The tags to run instead of the template's, if it prompts for it.
    type: list
    elements: str
  skip_tags:
    description:
      - The tags to skip instead of the template's, if it prompts for it.
    type: list
    elements: str
  diff_mode:
    description:
      - Whether tasks show what they change, instead of the template's setting, if it prompts for it.
    type: bool
  verbosity:
    description:
      - The verbosity, V(0) to V(5), instead of the template's, if it prompts for it.
    type: int
    choices: [0, 1, 2, 3, 4, 5]
  forks:
    description:
      - The forks instead of the template's, if it prompts for it.
    type: int
  timeout_seconds:
    description:
      - How many seconds the job may run instead of the template's timeout, if it prompts for it. V(0) is no limit.
    type: int
  start_at_task:
    description:
      - The task to start at instead of the template's, if it prompts for it.
    type: str
  credential_secrets:
    description:
      - >-
        The secrets that the job's machine credentials prompt on launch for, by credential name (or ID, if two have
        the same name) and secret: V(password), V(become_password) or V(ssh_key_passphrase) (needs Glodrik 0.3.0 or
        later). Each one they prompt for is needed, also for a relaunch: a job forgets them when it ends.
      - >-
        The credentials are those of the inventory's hosts and groups and the one for hosts without their own, see
        M(glodrik.platform.credential)'s O(glodrik.platform.credential#module:ask_at_launch).
    type: dict
  wait:
    description:
      - Whether to wait until the job has finished. The task then fails if the job didn't succeed.
    type: bool
    default: true
  wait_timeout:
    description:
      - How many seconds to wait. V(0) is no limit.
    type: int
    default: 0
  wait_interval:
    description:
      - How many seconds to wait between two looks at the job.
    type: int
    default: 2
extends_documentation_fragment:
  - glodrik.platform.connection
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
"""

EXAMPLES = r"""
- name: Patch one server
  glodrik.platform.job_launch:
    organization: Platform
    team: Linux
    template: Servers/Patching/Update servers
    limit: web1.example.com

- name: See what patching one server would change, with more output
  glodrik.platform.job_launch:
    organization: Platform
    team: Linux
    template: Servers/Patching/Update servers
    limit: web1.example.com
    job_type: check
    verbosity: 2

- name: Start a job with answers to its survey
  glodrik.platform.job_launch:
    organization: Platform
    team: Linux
    template: Create a server
    survey:
      server_size: large
    wait: false
  register: glodrik_create

- name: Patch the servers with the admin login's passwords
  glodrik.platform.job_launch:
    organization: Platform
    team: Linux
    template: Servers/Patching/Update servers
    credential_secrets:
      Admin login:
        password: "{{ admin_password }}"
        become_password: "{{ admin_password }}"

- name: Patch the servers, and once more those that failed
  block:
    - name: Patch the servers
      glodrik.platform.job_launch:
        organization: Platform
        team: Linux
        template: Servers/Patching/Update servers
      register: glodrik_patch
  rescue:
    - name: Patch the servers that failed again
      glodrik.platform.job_launch:
        relaunch: "{{ glodrik_patch.id }}"
        relaunch_hosts: failed
"""

RETURN = r"""
id:
  description: The job's ID.
  returned: when there is a job
  type: str
job:
  description: The job as Glodrik's API returns it.
  returned: when there is a job
  type: dict
url:
  description: The job's page in Glodrik.
  returned: when there is a job
  type: str
hosts:
  description: The results of each host, as in the play recap.
  returned: when the job has finished
  type: list
  elements: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import FIELDS
from ansible_collections.glodrik.platform.plugins.module_utils.module import FINISHED, GlodrikModule

CHOSEN = ("limit", "extra_vars", "survey", *FIELDS["choices"])


def work(module):
    if module.params["relaunch"]:
        return relaunch(module)
    p = module.params
    org, team = module.place()
    template = module.template(p["template"], team)
    if template is None:
        module.missing("template", p["template"])
        return {"changed": True}
    body = module.values("choices", org, team)[0]
    body.update({k: p[k] for k in ("limit", "extra_vars", "survey") if p[k] is not None})
    if p["credential_secrets"]:
        asked = module.client.post(f"/templates/{template['id']}/asked-credentials", body)
        body["credential_secrets"] = by_id(module, asked)
    if module.check_mode:
        return {"changed": True}
    return started(module, module.client.post(f"/templates/{template['id']}/launch", body))


def relaunch(module):
    p = module.params
    given = [x for x in CHOSEN if p[x] is not None]
    if given:
        module.fail(f"a relaunch takes the job's own choices: leave out {', '.join(given)}")
    if p["relaunch_hosts"] == "failed":
        job = module.client.get(f"/jobs/{p['relaunch']}")
        hosts = module.client.get(f"/jobs/{job['id']}/hosts")
        if job["status"] in FINISHED and not any(x["failed"] or x["unreachable"] for x in hosts):
            return {"changed": False, "msg": f"no host failed or was unreachable in job {job['number']}"}
    if module.check_mode:
        return {"changed": True}
    body = {"hosts": p["relaunch_hosts"], "revision": p["relaunch_revision"]}
    if p["credential_secrets"]:
        body["credential_secrets"] = by_id(module, module.client.get(f"/jobs/{p['relaunch']}/asked-credentials"))
    return started(module, module.client.post(f"/jobs/{p['relaunch']}/relaunch", body))


def by_id(module, asked):
    """credential_secrets by credential ID, from the credentials that the job prompts for (the API's AskedCredential
    list): names are its names, or IDs."""
    ids = {}
    for x in asked:
        ids.setdefault(x["name"], []).append(x["id"])
        ids[x["id"]] = [x["id"]]
    out = {}
    for key, values in module.params["credential_secrets"].items():
        found = ids.get(key, [])
        if not found:
            module.fail(f"credential_secrets: none of the job's credentials named {key!r} prompts on launch")
        if len(found) > 1:
            module.fail(f"credential_secrets: {len(found)} of the job's credentials are named {key!r}: use its ID")
        out[found[0]] = values
    return out


def started(module, job):
    p = module.params
    result = {"changed": True, "id": job["id"], "job": job, "url": module.job_url(job)}
    if p["wait"]:
        result["job"] = module.wait_for_job(job, p["wait_timeout"], p["wait_interval"])
        result["hosts"] = module.client.get(f"/jobs/{job['id']}/hosts")
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str"},
            "team": {"type": "str"},
            "template": {"type": "str"},
            "relaunch": {"type": "str"},
            "relaunch_hosts": {"type": "str", "default": "all", "choices": ["all", "failed"]},
            "relaunch_revision": {"type": "str", "default": "same", "choices": ["same", "latest"]},
            "limit": {"type": "str"},
            "extra_vars": {"type": "dict"},
            "survey": {"type": "dict"},
            "inventory": {"type": "str"},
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
            "credential_secrets": {"type": "dict", "no_log": True},
            "wait": {"type": "bool", "default": True},
            "wait_timeout": {"type": "int", "default": 0},
            "wait_interval": {"type": "int", "default": 2},
        },
        required_one_of=[("template", "relaunch")],
        mutually_exclusive=[("template", "relaunch")],
        required_by={"template": ("organization", "team")},
    )
    module.run(work)


if __name__ == "__main__":
    main()
