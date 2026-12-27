# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
"""What the modules share: the connection's options, finding objects by name, and making an object as wanted."""

from __future__ import annotations

import re
import time

from ansible.module_utils.basic import AnsibleModule, env_fallback

from .client import Client, GlodrikError
from .kinds import FIELDS, GLOBAL, KINDS, OWNED, same, stripped

UUID_RE = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
FINISHED = ("successful", "failed", "error", "canceled")
SECRET = "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"  # what Ansible shows for a value that must not be seen

AUTH = {
    "glodrik_url": {"type": "str", "fallback": (env_fallback, ["GLODRIK_URL"])},
    "glodrik_token": {"type": "str", "no_log": True, "fallback": (env_fallback, ["GLODRIK_TOKEN"])},
    "glodrik_username": {"type": "str", "fallback": (env_fallback, ["GLODRIK_USERNAME"])},
    "glodrik_password": {"type": "str", "no_log": True, "fallback": (env_fallback, ["GLODRIK_PASSWORD"])},
    "validate_certs": {"type": "bool", "default": True, "fallback": (env_fallback, ["GLODRIK_VALIDATE_CERTS"])},
    "ca_path": {"type": "path", "fallback": (env_fallback, ["GLODRIK_CA_FILE"])},
    "timeout": {"type": "int", "default": 30},
}

# The owner of an object: an organization, or one of its teams (doc fragment owner).
OWNER = {
    "organization": {"type": "str", "required": True},
    "team": {"type": "str"},
    "name": {"type": "str", "required": True},
    "new_name": {"type": "str"},
    "new_team": {"type": "str"},
}

# For modules with secrets (doc fragment secrets).
SECRETS = {"update_secrets": {"type": "bool", "default": True}}


class Planned(str):
    """In check mode, an object that an earlier task would have made: its name, where its ID would be."""


class GlodrikModule(AnsibleModule):
    def __init__(self, argument_spec, **kwargs):
        kwargs.setdefault("supports_check_mode", True)
        super().__init__(argument_spec={**AUTH, **argument_spec}, **kwargs)
        self.client = None
        self._lists = {}
        self._names = {}  # ID: name, for the diff

    def run(self, work):
        """Connects, does the work, and ends the module with the result it returns."""
        p = self.params
        try:
            self.client = Client(
                p["glodrik_url"],
                p["glodrik_token"],
                p["glodrik_username"],
                p["glodrik_password"],
                p["validate_certs"],
                p["ca_path"],
                p["timeout"],
            )
            result = work(self)
        except GlodrikError as e:
            self._close()
            self.fail_json(msg=str(e), status=e.status)
        self._close()
        self.exit_json(**{"changed": False, **(result or {})})

    def fail(self, msg, **more):
        self._close()
        self.fail_json(msg=msg, **more)

    def _close(self):
        if self.client is not None:
            self.client.close()

    # --- finding objects ---------------------------------------------------------------------------------------

    def objects(self, kind, path=None, **params):
        """The objects of a kind the user sees, each list asked for once."""
        if any(isinstance(x, Planned) for x in params.values()):
            return []
        path = path or KINDS[kind][0]
        key = (path, tuple(sorted(params.items())))
        if key not in self._lists:
            found = self.client.get(path, **params)
            self._lists[key] = found
            for x in found:
                if "id" in x:
                    self._names[x["id"]] = "/".join([*x.get("folder_path", []), x.get("name") or ""])
        return self._lists[key]

    def forget(self):
        self._lists = {}

    def missing(self, what, name):
        """A name that doesn't exist: an error, or in check mode what an earlier task would have made."""
        if not self.check_mode:
            self.fail(f"{what} {name!r} not found")
        self.warn(f"{what} {name!r} doesn't exist yet; check mode goes on as if it did")
        return Planned(name)

    def organization(self, name=None):
        """The organization's ID; None if there is none and the object should be absent."""
        name = name or self.params["organization"]
        for org in self.objects("organization"):
            if name in (org["name"], org["id"]):
                return org["id"]
        if self.params.get("state") == "absent":
            return None
        return self.missing("organization", name)

    def team(self, name, org):
        """The ID of a team of the organization; None for no team."""
        if not name:
            return None
        if isinstance(org, Planned):
            return Planned(name)
        for team in self.objects("team", organization=org):
            if name in (team["name"], team["id"]):
                return team["id"]
        if self.params.get("state") == "absent":
            return None
        return self.missing("team", name)

    def place(self):
        """The organization's and the team's IDs. Ends the module if an absent object's place doesn't exist."""
        org = self.organization()
        team = self.team(self.params.get("team"), org) if org else None
        if org is None or (self.params.get("team") and team is None):
            self._close()
            self.exit_json(changed=False)
        return org, team

    def owned(self, kind, name, org, team):
        """The object of this name that the team owns, or the organization itself without a team."""
        if isinstance(org, Planned) or isinstance(team, Planned):
            return None
        for x in self.objects(kind, organization=org):
            if x["team_id"] == team and name in (x["name"], x["id"]):
                return x
        return None

    def ref(self, kind, name, org, team=None):
        """The ID of an object that another one names: one of the team's, else the organization's, else the only
        one of that name in another team (shared, if the user may use it)."""
        if UUID_RE.match(name):
            return name
        label = KINDS[kind][1]
        if kind in GLOBAL:
            found = [x for x in self.objects(kind) if x["name"] == name]
            return found[0]["id"] if found else self.missing(label, name)
        if isinstance(org, Planned):
            return Planned(name)
        found = [x for x in self.objects(kind, organization=org) if x["name"] == name]
        for owner in (team, None):
            for x in found:
                if x["team_id"] == owner:
                    return x["id"]
        if len(found) > 1:
            self.fail(f"{len(found)} teams have a {label} {name!r}: give the ID of the one you mean")
        return found[0]["id"] if found else self.missing(label, name)

    def container(self, kind, name, org, team):
        """The ID of the object that holds others (an inventory, a project): the team's if a team is given, else as
        ref() finds it. None if it doesn't exist and what it holds should be absent."""
        if UUID_RE.match(name):
            return name
        if team:
            found = self.owned(kind, name, org, team)
            found = found and found["id"]
        else:
            found = next((x["id"] for x in self.objects(kind, organization=org) if x["name"] == name), None)
            found = found and self.ref(kind, name, org)
        if found is None and self.params.get("state") != "absent":
            return self.missing(KINDS[kind][1], name)
        return found

    def owner_of(self, kind, id, org):
        """The ID of the team that owns an object: what it holds names things from that team's point of view."""
        if isinstance(id, Planned) or isinstance(org, Planned):
            return None
        return next((x["team_id"] for x in self.objects(kind, organization=org) if x["id"] == id), None)

    def folder(self, path, team):
        """The ID of a team's folder by its path (Linux/Patching); None for the top level."""
        names = [x for x in (path or "").split("/") if x]
        if not names:
            return None
        if isinstance(team, Planned):
            return Planned(path)
        for x in self.objects("folder", team=team):
            if x["path"] == names:
                return x["id"]
        if self.params.get("state") == "absent":
            return Planned(path)
        return self.missing("folder", path)

    def template(self, path, team):
        """A team's template by its path (Linux/Patching/Update servers), or None."""
        if isinstance(team, Planned):
            return None
        names = [x for x in path.split("/") if x]
        for x in self.objects("template", team=team):
            if path == x["id"] or [*x["folder_path"], x["name"]] == names:
                return x
        return None

    def scope(self, scope_type, name, org, team):
        """The ID of a place that a role or a notification is on; None if there is none."""
        if isinstance(org, Planned):
            return Planned(name or "")
        if scope_type == "organization":
            return org
        if not name:
            self.fail(f"scope_name is required for scope_type {scope_type}")
        if scope_type == "team":
            return self.team(name, org)
        if scope_type in ("folder", "template"):
            if not team:
                self.fail(f"scope_team is required for scope_type {scope_type}")
            if scope_type == "folder":
                found = self.folder(name, team)
                return None if isinstance(found, Planned) and self.params.get("state") == "absent" else found
            found = self.template(name, team)
            if found is None and self.params.get("state") != "absent":
                return self.missing("template", name)
            return found and found["id"]
        return self.container(scope_type, name, org, team)

    # --- options to fields and back ----------------------------------------------------------------------------

    def values(self, kind, org=None, team=None, given=None):
        """(wanted, secrets): the API's fields from the options that are set."""
        given = self.params if given is None else given
        wanted, secrets = {}, {}
        for option, field in FIELDS[kind].items():
            value = given.get(option)
            if value is None:
                continue
            key = field.key or option
            if field.secret:
                secrets[key] = value or None
            elif field.ref and field.many:
                wanted[key] = [
                    x if x == "library" and option == "galaxy_credentials" else self.ref(field.ref, x, org, team)
                    for x in value
                ]
            elif field.ref:
                wanted[key] = self.ref(field.ref, value, org, team) if value else None
            elif field.clear and value in ("", 0, {}):
                wanted[key] = None
            elif field.joined or field.names:
                wanted[key] = field.to_api(value)
            else:
                wanted[key] = stripped(value) if field.strip else value
        return wanted, secrets

    def shown(self, value):
        """A value for the diff: names instead of IDs."""
        if isinstance(value, list):
            return [self.shown(x) for x in value]
        if isinstance(value, dict):
            return {k: self.shown(v) for k, v in value.items()}
        return self._names.get(value, value) if isinstance(value, str) else value

    def need(self, existing, *options):
        """Options that only a new object needs."""
        if existing is None:
            missing = [o for o in options if self.params.get(o) in (None, "")]
            if missing:
                message = f"{self.params.get('name')!r} doesn't exist yet: {', '.join(missing)} needed to make it"
                if not self.check_mode:
                    self.fail(message)
                self.warn(message)  # an earlier task may make it

    # --- changing objects --------------------------------------------------------------------------------------

    def ensure(self, kind, existing, wanted, secrets=None, create=None, path=None, update_secrets=None, flags=None):
        """Makes the object as wanted (state present) or removes it (absent), and returns the module's result.

        wanted: the API's fields; secrets: those the API never returns; create: fields only a new object takes;
        flags: {secret: the field that says whether the object has one}.
        """
        fields = {f.key or o: f for o, f in FIELDS.get(kind, {}).items()}
        flags = flags or {k: f.flag for k, f in fields.items() if f.secret}
        path, label = path or KINDS[kind][0], KINDS.get(kind, (None, kind.replace("_", " ")))[1]
        secrets = secrets or {}
        if update_secrets is None:
            update_secrets = self.params.get("update_secrets", True)

        if self.params.get("state", "present") == "absent":
            if existing is None:
                return {"changed": False}
            if not self.check_mode:
                self.client.delete(f"{path}/{existing['id']}")
            before = {"name": existing.get("name"), **{k: existing.get(k) for k in fields if k in existing}}
            return {"changed": True, "id": existing["id"], "diff": self._before_after(before, {})}

        if existing is None:
            body = {**(create or {}), **{k: v for k, v in {**wanted, **secrets}.items() if v is not None}}
            after = {k: SECRET if k in secrets else v for k, v in body.items()}
            made = after if self.check_mode else self.client.post(path, body)
            return {"changed": True, "id": made.get("id"), "object": made, "diff": self._before_after({}, after)}

        change = {}
        for key, value in wanted.items():
            field = fields.get(key)
            if field is not None and field.fixed:
                if existing.get(key) != value:
                    self.fail(
                        f"the {key} of {label} {existing.get('name')!r} is {existing.get(key)} and can't change to "
                        f"{value}: remove it first"
                    )
            elif not (same(field, existing.get(key), value) if field is not None else existing.get(key) == value):
                change[key] = value
        before = {k: existing.get(k) for k in change}
        after = dict(change)
        for key, value in secrets.items():
            has = existing.get(flags.get(key), True)
            if (value is not None and (update_secrets or not has)) or (value is None and has):
                change[key] = value
                before[key] = SECRET if has else None
                after[key] = SECRET if value is not None else None
                if value is not None and has:
                    after[key] = SECRET + " (set again)"
        if not change:
            return {"changed": False, "id": existing["id"], "object": existing}
        made = {**existing, **after} if self.check_mode else self.client.patch(f"{path}/{existing['id']}", change)
        changed = True
        if not self.check_mode and not set(change) & set(secrets):
            # The API may store a value in another form: what it answers is what counts.
            changed = any(made.get(k) != existing.get(k) for k in change)
        return {"changed": changed, "id": existing["id"], "object": made, "diff": self._before_after(before, after)}

    def _before_after(self, before, after):
        return {"before": self.shown(before), "after": self.shown(after)}

    def manage_owned(self, kind, prepare=None, flags=None):
        """An object of an organization or a team, by name: new_name renames it, new_team moves it.
        prepare(existing, wanted, secrets) may change them."""
        p = self.params
        org, team = self.place()
        if kind not in OWNED:
            raise ValueError(kind)
        name, target, moved = p["name"], p.get("new_name") or p["name"], team
        existing = self.owned(kind, name, org, team)
        if p["state"] == "present" and p.get("new_team") is not None:
            moved = self.team(p["new_team"], org)
        if existing is None and p["state"] == "present" and (target, moved) != (name, team):
            existing = self.owned(kind, target, org, moved)
        if p["state"] == "absent":
            return self.ensure(kind, existing, {})
        wanted, secrets = self.values(kind, org, moved)
        if prepare is not None:
            prepare(existing, wanted, secrets)
        if existing is None:
            create = {"name": target, **({"team_id": moved} if moved else {"organization_id": org})}
            return self.ensure(kind, None, wanted, secrets, create, flags=flags)
        if target != existing["name"] and existing["id"] != target:
            wanted["name"] = target
        if existing["team_id"] != moved:
            wanted["team_id"] = moved
        return self.ensure(kind, existing, wanted, secrets, flags=flags)

    # --- jobs --------------------------------------------------------------------------------------------------

    def wait_for_job(self, job, timeout, interval, fail=True):
        """The job once it finished. Fails the module for one that didn't succeed, or after timeout seconds."""
        started = time.monotonic()
        while job["status"] not in FINISHED:
            if timeout and time.monotonic() - started >= timeout:
                self.fail(
                    f"job {job['number']} hasn't finished after {timeout} seconds (status {job['status']})",
                    id=job["id"],
                    job=job,
                    url=self.job_url(job),
                )
            time.sleep(interval)
            job = self.client.get(f"/jobs/{job['id']}")
        if fail and job["status"] != "successful":
            why = f": {job['error']}" if job.get("error") else ""
            self.fail(
                f"job {job['number']} ended with status {job['status']}{why}",
                id=job["id"],
                job=job,
                url=self.job_url(job),
            )
        return job

    def job_url(self, job):
        return f"{self.client.url}/jobs/{job['id']}"
