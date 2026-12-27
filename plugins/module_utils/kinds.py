# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
"""Glodrik's objects: where the API has them, and which module option is which of their fields. The modules turn
options into requests with it, the export module objects into options."""

from __future__ import annotations


class Field:
    """One option of a module.

    key: the API's field (default: the option's name); ref: the option is the name of an object of this kind, the
    field its ID; many: a list of them; default: what the API takes if it's left out (the export leaves it out too);
    ordered: whether a list's order matters; strip: dicts whose empty keys mean nothing; secret: the API never
    returns it, flag is the field that says it's set; fixed: only for new objects; clear: "" or 0 empties the field;
    joined: a list that the API keeps as comma-separated text; names: {option's value: the API's}, for each element of
    a list.
    """

    def __init__(
        self,
        key=None,
        ref=None,
        many=False,
        default=None,
        ordered=False,
        strip=False,
        secret=False,
        flag=None,
        fixed=False,
        clear=False,
        joined=False,
        names=None,
    ):
        self.key, self.ref, self.many, self.default = key, ref, many, default
        self.ordered, self.strip, self.secret, self.flag = ordered, strip, secret, flag
        self.fixed, self.clear = fixed, clear or (ref is not None and not many)
        self.joined, self.names = joined, names or {}

    def to_api(self, value):
        """An option's value as the API's field, for one that is joined or has names."""
        if isinstance(value, list):
            value = [self.names.get(x, x) for x in value]
            return ",".join(value) if self.joined else value
        return self.names.get(value, value)

    def from_api(self, value):
        """The other way."""
        back = {v: k for k, v in self.names.items()}
        if self.joined:
            value = [x for x in value.split(",") if x]
        if isinstance(value, list):
            return [back.get(x, x) for x in value]
        return back.get(value, value)


# Run options and prompts: the option's name if the API's is another.
_RUN_NAMES = {"job_type": "check_mode", "timeout_seconds": "timeout"}
_JOB_TYPE = {"run": False, "check": True}


# kind: (path of the list, what messages call it)
KINDS = {
    "organization": ("/organizations", "organization"),
    "team": ("/teams", "team"),
    "user": ("/users", "user"),
    "user_group": ("/groups", "group"),
    "credential": ("/credentials", "credential"),
    "gateway": ("/gateways", "gateway"),
    "execution_environment": ("/execution-environments", "execution environment"),
    "project": ("/projects", "project"),
    "inventory": ("/inventories", "inventory"),
    "folder": ("/folders", "folder"),
    "template": ("/templates", "template"),
    "schedule": ("/schedules", "schedule"),
    "notifier": ("/notifiers", "notifier"),
    "namespace": ("/namespaces", "namespace"),
    "remote_source": ("/remote-sources", "remote source"),
    "worker": ("/workers", "worker"),
    "zone": ("/zones", "zone"),
}

# Kinds of the whole installation, by name: no organization, no team.
GLOBAL = ("zone",)

# Lists of a configuration with entries of the whole installation: no organization.
NO_ORGANIZATION = ("organizations", "users", "zones")

# Kinds owned by an organization or one of its teams.
OWNED = (
    "credential",
    "gateway",
    "execution_environment",
    "project",
    "inventory",
    "notifier",
    "namespace",
    "remote_source",
)

FIELDS = {
    "organization": {
        "description": Field(default=""),
    },
    "team": {
        "description": Field(default=""),
    },
    # An organization's and a team's defaults: they name objects that can only exist after it.
    "organization_defaults": {
        "galaxy_credentials": Field("galaxy_credential_ids", ref="credential", many=True, ordered=True),
        "default_credential": Field("default_credential_id", ref="credential"),
        "default_vault_credentials": Field("default_vault_credential_ids", ref="credential", many=True),
        "default_execution_environment": Field("default_execution_environment_id", ref="execution_environment"),
    },
    "team_defaults": {
        "default_credential": Field("default_credential_id", ref="credential"),
        "default_vault_credentials": Field("default_vault_credential_ids", ref="credential", many=True),
        "default_execution_environment": Field("default_execution_environment_id", ref="execution_environment"),
    },
    "user": {
        "full_name": Field("name", default=""),
        "email": Field(default=""),
        "is_admin": Field(default=False),
    },
    "user_group": {
        "description": Field(default=""),
        "directory_groups": Field(),
    },
    "grant": {
        "removes": Field(),
    },
    "credential": {
        "kind": Field(default="ssh", fixed=True),
        "username": Field(default=""),
        "url": Field(clear=True),
        "auth_url": Field(clear=True),
        "certificates": Field(clear=True),
        "platform": Field(default="unix"),
        "connection": Field(strip=True),
        "environment": Field(strip=True),
        "password": Field(secret=True, flag="has_password"),
        "ssh_private_key": Field(secret=True, flag="has_ssh_private_key"),
        "ssh_key_passphrase": Field(secret=True, flag="has_ssh_key_passphrase"),
        "become_password": Field(secret=True, flag="has_become_password"),
        "client_certificate": Field(secret=True, flag="has_client_certificate"),
        "ask_at_launch": Field(),
    },
    "gateway": {
        "kind": Field(default="gateway", fixed=True),
        "address": Field(),
        "port": Field(default=2222),
        "via": Field("via_id", ref="gateway"),
        "members": Field("member_ids", ref="gateway", many=True),
    },
    "execution_environment": {
        "description": Field(default=""),
        "image": Field(),
        "pull": Field(default="missing"),
        "registry_credential": Field("registry_credential_id", ref="credential"),
    },
    "project": {
        "description": Field(default=""),
        "kind": Field(default="git", fixed=True),
        "path": Field(),
        "url": Field(),
        "branch": Field(clear=True),
        "credential": Field("credential_id", ref="credential"),
        "update_on_launch": Field(default=False),
        "update_cache_seconds": Field(default=0),
        "allow_branch_override": Field(default=False),
        "sync_on_push": Field(default=False),
        "track_submodules": Field(default=False),
        "lfs": Field(default=False),
        "skip_tls_verify": Field(default=False),
        "proxy_direct": Field(default=False),
        "proxy_credential": Field("proxy_credential_id", ref="credential"),
        "ca_credential": Field("ca_credential_id", ref="credential"),
        "sync_timeout_seconds": Field(default=300),
        "install_requirements": Field(default=True),
    },
    "inventory": {
        "description": Field(default=""),
        "variables": Field("vars"),
        "gateway": Field("gateway_id", ref="gateway"),
        "zone": Field("zone_id", ref="zone"),
    },
    "inventory_source": {
        "description": Field(default=""),
        "kind": Field(default="project", fixed=True),
        "project": Field("project_id", ref="project"),
        "path": Field(),
        "branch": Field(clear=True),
        "limit": Field(default=""),
        "verbosity": Field(default=0),
        "options": Field(),
        "credentials": Field("credential_ids", ref="credential", many=True),
        "vault_credentials": Field("vault_credential_ids", ref="credential", many=True),
        "execution_environment": Field("execution_environment_id", ref="execution_environment"),
        "proxy_credential": Field("proxy_credential_id", ref="credential"),
        "ca_credential": Field("ca_credential_id", ref="credential"),
        "sync_after_project": Field(default=False),
        "keep_if_unread": Field(default=False),
        "update_on_launch": Field(default=False),
        "update_cache_seconds": Field(default=0),
        "timeout_seconds": Field(default=300),
        "enabled_var": Field(default=""),
        "enabled_value": Field(default=""),
        "machine_credential": Field("credential_id", ref="credential"),
        "gateway": Field("gateway_id", ref="gateway"),
        "zone": Field("zone_id", ref="zone"),
    },
    "inventory_host": {
        "address": Field(),
        "port": Field(clear=True),
        "variables": Field("vars"),
        "credential": Field("credential_id", ref="credential"),
        "gateway": Field("gateway_id", ref="gateway"),
        "zone": Field("zone_id", ref="zone"),
        "enabled": Field(default=True),
    },
    "inventory_group": {
        "hosts": Field(),
        "children": Field(),
        "variables": Field("vars"),
        "priority": Field(),
        "credential": Field("credential_id", ref="credential"),
        "gateway": Field("gateway_id", ref="gateway"),
        "zone": Field("zone_id", ref="zone"),
    },
    "template": {
        "description": Field(default=""),
        "project": Field("project_id", ref="project"),
        "playbook": Field(),
        "branch": Field(clear=True),
        "inventory": Field("inventory_id", ref="inventory"),
        "credential": Field("credential_id", ref="credential"),
        "vault_credentials": Field("vault_credential_ids", ref="credential", many=True),
        "application_credentials": Field("application_credential_ids", ref="credential", many=True),
        "execution_environment": Field("execution_environment_id", ref="execution_environment"),
        "limit": Field(),
        "prompts": Field(names=_RUN_NAMES),
        "delegate_hosts": Field(),
        "strict_scope": Field(default=False),
        "allow_simultaneous": Field(default=False),
        "fact_cache": Field(default=True),
        "webhook_enabled": Field(default=False),
        "host_requests_enabled": Field(default=False),
        "extra_vars": Field(),
        "survey": Field(strip=True, ordered=True, clear=True),
        "survey_enabled": Field(default=True),
        "timeout_seconds": Field(default=0),
        "job_type": Field("check_mode", default=False, names=_JOB_TYPE),
        "job_tags": Field(default="", joined=True),
        "skip_tags": Field(default="", joined=True),
        "diff_mode": Field(default=False),
        "verbosity": Field(default=0),
        "forks": Field(default=0),
        "start_at_task": Field(default=""),
        "force_handlers": Field(default=False),
        "become": Field(default=False),
    },
    "schedule": {
        "description": Field(default=""),
        "enabled": Field(default=True),
        "timezone": Field(),
        "rule": Field(ordered=True),
        "overlap": Field(default="skip"),
        "limit": Field(clear=True),
        "extra_vars": Field(),
    },
    # What a schedule or a launch chooses instead of the template's settings.
    "choices": {
        "inventory": Field("inventory_id", ref="inventory"),
        "credential": Field("credential_id", ref="credential"),
        "vault_credentials": Field("vault_credential_ids", ref="credential", many=True),
        "application_credentials": Field("application_credential_ids", ref="credential", many=True),
        "execution_environment": Field("execution_environment_id", ref="execution_environment"),
        "branch": Field(),
        "job_type": Field("check_mode", names=_JOB_TYPE),
        "job_tags": Field(joined=True),
        "skip_tags": Field(joined=True),
        "diff_mode": Field(),
        "verbosity": Field(),
        "forks": Field(),
        "timeout_seconds": Field(),
        "start_at_task": Field(),
    },
    "notifier": {
        "description": Field(default=""),
        "kind": Field(default="email", fixed=True),
        "credential": Field("credential_id", ref="credential"),
        "sender": Field(default=""),
        "webhook_url": Field(secret=True, flag="has_webhook_url"),
        "recipients": Field(),
        "notify_launcher": Field(default=False),
        "timezone": Field(default="UTC"),
        "include_output": Field(default=True),
    },
    "namespace": {
        "description": Field(default=""),
        "links": Field(strip=True, ordered=True),
    },
    "remote_source": {
        "description": Field(default=""),
        "kind": Field(default="galaxy", fixed=True),
        "project": Field("project_id", ref="project"),
        "url": Field(default=""),
        "credential": Field("credential_id", ref="credential"),
        "proxy_credential": Field("proxy_credential_id", ref="credential"),
        "ca_credential": Field("ca_credential_id", ref="credential"),
        "zone": Field("zone_id", ref="zone"),
        "skip_tls_verify": Field(default=False),
        "proxy_direct": Field(default=False),
        "collections": Field(strip=True),
        "roles": Field(strip=True),
        "git_mode": Field(default="tags"),
        "git_tag": Field(clear=True),
        "git_branch": Field(clear=True),
        "version_regex": Field(clear=True),
        "latest_count": Field(clear=True),
        "ansible_version": Field(clear=True),
        "prereleases": Field(default=False),
        "dependencies": Field(default=True),
        "timeout_seconds": Field(default=3600),
    },
    "worker": {
        "self_heal": Field(),
        "self_heal_minutes": Field(),
        "parallel_jobs": Field(clear=True),
        "library_jobs": Field(clear=True),
        "library_threads": Field(clear=True),
    },
    "zone": {
        "description": Field(default=""),
    },
}

# A new template's host request settings (GET /templates/{id}/host-requests).
HOST_REQUESTS = {
    "auth": "token",
    "ca_id": None,
    "match": [{"field": "san_dns", "value": "{{ inventory_hostname }}"}],
    "reported_address": False,
}


def stripped(value):
    """Without keys that have no value, at every level."""
    if isinstance(value, dict):
        return {k: stripped(v) for k, v in value.items() if v is not None}
    if isinstance(value, list):
        return [stripped(v) for v in value]
    return value


def _key(value):
    return repr(sorted(value.items())) if isinstance(value, dict) else repr(value)


def same(field, have, want):
    """Whether an object has this value already."""
    if field.strip:
        have, want = stripped(have), stripped(want)
    if not have and not want and not isinstance(have, (bool, int)) and not isinstance(want, (bool, int)):
        return True  # None, "", [] and {}: nothing
    if isinstance(have, list) and isinstance(want, list) and not field.ordered:
        return sorted(have, key=_key) == sorted(want, key=_key)
    if isinstance(have, bool) is not isinstance(want, bool):
        return False
    return have == want


# --- configuration (the config lookup, the export module and the role) ------------------------------------------

_OWNED = ("team", "name")
_PLACE = ("scope_type", "scope_team", "scope_name")
# Each list of a configuration, with the options that say which object an entry is.
CONFIG = {
    "organizations": ("name",),
    "users": ("username",),
    "zones": ("name",),
    "teams": ("name",),
    "user_groups": ("name",),
    "credentials": _OWNED,
    "execution_environments": _OWNED,
    "gateways": _OWNED,
    "notifiers": _OWNED,
    "namespaces": ("name",),
    "library_files": ("path",),
    "remote_sources": _OWNED,
    "projects": _OWNED,
    "inventories": _OWNED,
    "inventory_hosts": ("team", "inventory", "name"),
    "inventory_groups": ("team", "inventory", "name"),
    "inventory_sources": ("team", "inventory", "name"),
    "folders": ("team", "path"),
    "templates": ("team", "folder", "name"),
    "schedules": ("team", "template", "project", "inventory_source", "remote_source", "name"),
    "webhook_secrets": ("team", "project", "template", "name"),
    "notification_subscriptions": ("notifier", *_PLACE),
    "grants": (*_PLACE, "user", "group", "share_with"),
}
# Lists whose entries aren't a team's.
NO_TEAM = (
    "organizations",
    "users",
    "zones",
    "teams",
    "user_groups",
    "library_files",
    "notification_subscriptions",
    "grants",
)


def identity(kind, entry, organization=None):
    """What tells one entry of a configuration from another: two of the same are the same object."""
    values = [entry.get(x) or None for x in CONFIG[kind]]
    if "scope_type" in CONFIG[kind]:
        values[CONFIG[kind].index("scope_type")] = entry.get("scope_type") or "organization"
    if kind == "schedules" and entry.get("inventory_source"):
        values.append(entry.get("inventory"))
    if kind not in NO_ORGANIZATION:
        values.append(entry.get("organization") or organization)
    return tuple(str(x).strip("/") if x is not None else None for x in values)
