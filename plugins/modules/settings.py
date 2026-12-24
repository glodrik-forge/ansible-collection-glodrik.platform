#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: settings
short_description: Manage Glodrik's settings
version_added: "1.0.0"
description:
  - Changes the settings of the whole installation. Needs a system admin.
  - Only the options that are set are changed. An empty text or list goes back to the default.
  - A setting that an environment variable of Glodrik's API sets can't be changed.
author:
  - René Koch (@scrat14)
options:
  public_url:
    description:
      - Glodrik's address for its users, such as in notifications.
    type: str
  date_format:
    description:
      - How dates look.
    type: str
    choices:
      - iso
      - eu
      - uk
      - us
  oidc_issuer:
    description:
      - >-
        Single sign-on: the provider's issuer URL.
    type: str
  oidc_client_id:
    description:
      - >-
        Single sign-on: the client ID.
    type: str
  oidc_client_secret:
    description:
      - >-
        Single sign-on: the client secret.
    type: str
  oidc_name:
    description:
      - >-
        Single sign-on: the name of the button on the login page.
    type: str
  oidc_scopes:
    description:
      - >-
        Single sign-on: the scopes to ask for.
    type: str
  oidc_username_claim:
    description:
      - >-
        Single sign-on: the claim with the username.
    type: str
  oidc_groups_claim:
    description:
      - >-
        Single sign-on: the claim with the groups.
    type: str
  oidc_admin_groups:
    description:
      - >-
        Single sign-on: the provider's groups whose members are system admins.
    type: list
    elements: str
  oidc_link_by_name:
    description:
      - >-
        Single sign-on: whether a sign-in takes over Glodrik's own user of the same name.
    type: bool
  oidc_ca:
    description:
      - >-
        Single sign-on: the CA certificates of the provider, in PEM format.
    type: str
  cert_validity_hours:
    description:
      - How many hours the SSH certificates of jobs are valid.
    type: float
  worker_offline_seconds:
    description:
      - After how many seconds without a sign of life a worker is offline.
    type: float
  no_worker_timeout_seconds:
    description:
      - After how many seconds a job fails that no worker can take.
    type: float
  fact_cache_hours:
    description:
      - >-
        How many hours after they were gathered jobs of templates with the fact cache get a host's facts; V(0) is
        always (needs Glodrik 0.3.0 or later).
    type: float
  test_run_max_mb:
    description:
      - The largest upload of a test run, in MB.
    type: float
  library_max_mb:
    description:
      - The largest file in the Library, in MB.
    type: float
  event_retention_days:
    description:
      - After how many days the output of jobs is deleted.
    type: int
  commit_retention_days:
    description:
      - After how many days unused commits of projects are deleted.
    type: int
  mask_patterns:
    description:
      - Regular expressions for what is masked in the output of jobs.
    type: list
    elements: str
  otlp_endpoint:
    description:
      - The OpenTelemetry collector's address.
    type: str
  otlp_headers:
    description:
      - The headers for the OpenTelemetry collector, such as a login.
    type: str
  metrics_retention_15s_days:
    description:
      - How many days metrics are kept every 15 seconds.
    type: int
  metrics_retention_1m_days:
    description:
      - How many days metrics are kept every minute.
    type: int
  metrics_retention_1h_days:
    description:
      - How many days metrics are kept every hour.
    type: int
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
- name: Keep the output of jobs for half a year
  glodrik.platform.settings:
    public_url: https://glodrik.example.com
    date_format: eu
    event_retention_days: 180

- name: Single sign-on
  glodrik.platform.settings:
    oidc_issuer: https://sso.example.com/realms/example
    oidc_client_id: glodrik
    oidc_client_secret: "{{ glodrik_oidc_secret }}"
    oidc_admin_groups:
      - glodrik-admins
"""

RETURN = r"""
settings:
  description: All settings with their values, where they come from and their defaults. Secrets have no value.
  returned: always
  type: list
  elements: dict
"""

from ansible_collections.glodrik.platform.plugins.module_utils.module import (
    AUTH,
    SECRET,
    SECRETS,
    GlodrikModule,
)

SECRET_KEYS = ("oidc_client_secret", "otlp_headers")


def work(module):
    p = module.params
    have = {x["key"]: x for x in module.client.get("/settings")["settings"]}
    change, before, after = {}, {}, {}
    for key, value in p.items():
        if key in AUTH or key == "update_secrets" or value is None:
            continue
        if key not in have:
            module.fail(f"this Glodrik has no setting {key}")
        setting = have[key]
        if key in SECRET_KEYS:
            if (value and setting["set"] and not p["update_secrets"]) or (not value and not setting["set"]):
                continue
            before[key], after[key] = SECRET if setting["set"] else None, SECRET + " (set again)" if value else None
        else:
            want = value if value not in ("", []) else setting["default"]
            if isinstance(want, str) and key != "oidc_ca":
                want = want.strip().rstrip("/") if "://" in want else want.strip()
            elif isinstance(want, str):
                want = want.strip()
            current = setting["value"]
            if key == "oidc_admin_groups":
                want, current = sorted(want or []), sorted(current or [])
            if want == current:
                continue
            before[key], after[key] = current, want
        change[key] = value
    if change and not module.check_mode:
        have = {x["key"]: x for x in module.client.patch("/settings", change)["settings"]}
    result = {"changed": bool(change), "settings": list(have.values())}
    if change:
        result["diff"] = {"before": before, "after": after}
    return result


def main():
    module = GlodrikModule(
        argument_spec={
            **SECRETS,
            "public_url": {"type": "str"},
            "date_format": {"type": "str", "choices": ["iso", "eu", "uk", "us"]},
            "oidc_issuer": {"type": "str"},
            "oidc_client_id": {"type": "str"},
            "oidc_client_secret": {"type": "str", "no_log": True},
            "oidc_name": {"type": "str"},
            "oidc_scopes": {"type": "str"},
            "oidc_username_claim": {"type": "str"},
            "oidc_groups_claim": {"type": "str"},
            "oidc_admin_groups": {"type": "list", "elements": "str"},
            "oidc_link_by_name": {"type": "bool"},
            "oidc_ca": {"type": "str"},
            "cert_validity_hours": {"type": "float"},
            "worker_offline_seconds": {"type": "float"},
            "no_worker_timeout_seconds": {"type": "float"},
            "fact_cache_hours": {"type": "float"},
            "test_run_max_mb": {"type": "float"},
            "library_max_mb": {"type": "float"},
            "event_retention_days": {"type": "int"},
            "commit_retention_days": {"type": "int"},
            "mask_patterns": {"type": "list", "elements": "str"},
            "otlp_endpoint": {"type": "str"},
            "otlp_headers": {"type": "str", "no_log": True},
            "metrics_retention_15s_days": {"type": "int"},
            "metrics_retention_1m_days": {"type": "int"},
            "metrics_retention_1h_days": {"type": "int"},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
