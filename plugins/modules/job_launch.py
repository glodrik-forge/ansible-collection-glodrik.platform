#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: job_launch
short_description: Launch a template
version_added: "1.0.0"
description:
  - Launches a template in Glodrik and waits for the job.
author:
  - René Koch (@scrat14)
options:
  organization:
    description:
      - The name of its organization.
    type: str
    required: true
  team:
    description:
      - The name of the team it belongs to.
    type: str
    required: true
  template:
    description:
      - The template with its folder, such as V(Servers/Patching/Update servers).
    type: str
    required: true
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

from ansible_collections.glodrik.platform.plugins.module_utils.module import GlodrikModule


def work(module):
    p = module.params
    org, team = module.place()
    template = module.template(p["template"], team)
    if template is None:
        module.missing("template", p["template"])
        return {"changed": True}
    body = module.values("choices", org, team)[0]
    body.update({k: p[k] for k in ("limit", "extra_vars", "survey") if p[k] is not None})
    if module.check_mode:
        return {"changed": True}
    job = module.client.post(f"/templates/{template['id']}/launch", body)
    result = {"changed": True, "id": job["id"], "job": job, "url": module.job_url(job)}
    if p["wait"]:
        result["job"] = module.wait_for_job(job, p["wait_timeout"], p["wait_interval"])
        result["hosts"] = module.client.get(f"/jobs/{job['id']}/hosts")
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            "organization": {"type": "str", "required": True},
            "team": {"type": "str", "required": True},
            "template": {"type": "str", "required": True},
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
            "wait": {"type": "bool", "default": True},
            "wait_timeout": {"type": "int", "default": 0},
            "wait_interval": {"type": "int", "default": 2},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
