# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
"""An organization's or a team's objects as the options of the modules that make them."""

from __future__ import annotations

from .kinds import FIELDS, GLOBAL, HOST_REQUESTS, stripped


class Export:
    def __init__(self, module, org, team=None):
        self.module, self.org, self.team = module, org, team
        self.teams = {x["id"]: x["name"] for x in module.objects("team", organization=org)}
        self.secrets = []
        self._lists = {}

    def run(self, kinds=None):
        makers = {
            "organizations": self.organizations,
            "zones": self.zones,
            "teams": self.team_list,
            "user_groups": self.user_groups,
            "credentials": lambda: self.owned("credential"),
            "execution_environments": lambda: self.owned("execution_environment"),
            "gateways": self.gateways,
            "projects": lambda: self.owned("project"),
            "inventories": lambda: self.owned("inventory"),
            "inventory_sources": self.inventory_sources,
            "inventory_hosts": self.inventory_hosts,
            "inventory_groups": self.inventory_groups,
            "folders": self.folders,
            "templates": self.templates,
            "namespaces": lambda: self.owned("namespace"),
            "remote_sources": lambda: self.owned("remote_source"),
            "schedules": self.schedules,
            "webhook_secrets": self.webhook_secrets,
            "notifiers": lambda: self.owned("notifier"),
            "notification_subscriptions": self.subscriptions,
            "grants": self.grants,
        }
        config = {}
        for kind, make in makers.items():
            if (kinds is None or kind in kinds) and (found := make()):
                config[kind] = found
        return {"config": config, "secrets": self.secrets}

    # --- names -------------------------------------------------------------------------------------------------

    def all(self, kind):
        """The organization's objects of a kind, whoever owns them."""
        return self.module.objects(kind, organization=self.org)

    def mine(self, kind):
        """Those to export: the team's, or without a team all of the organization; not what comes with Glodrik."""
        found = [x for x in self.all(kind) if not x.get("built_in") and x.get("kind") != "built_in"]
        return [x for x in found if self.team is None or x["team_id"] == self.team]

    def name_of(self, kind, id, team):
        """What names the object from the team's point of view: its name, or its ID where that isn't enough."""
        if kind in GLOBAL:
            return next((x["name"] for x in self.module.objects(kind) if x["id"] == id), id)
        own = next((x for x in self.all(kind) if x["id"] == id), None)
        if own is None:
            return id
        same_name = [x for x in self.all(kind) if x["name"] == own["name"]]
        for owner in (team, None):
            for x in same_name:
                if x["team_id"] == owner:
                    return own["name"] if x["id"] == id else id
        return own["name"] if len(same_name) == 1 else id

    def options(self, kind, obj, team):
        """The object's fields as options, without those that have the default."""
        out = {}
        for option, field in FIELDS[kind].items():
            if field.secret:
                continue
            value = obj.get(field.key or option)
            if field.strip:
                value = stripped(value)
            if value in (None, "", [], {}) or value == field.default and type(value) is type(field.default):
                if not (field.fixed and value is not None):
                    continue
            if field.ref and field.many:
                value = [x if x == "library" else self.name_of(field.ref, x, team) for x in value]
            elif field.ref:
                value = self.name_of(field.ref, value, team)
            elif field.joined or field.names:
                value = field.from_api(value)
            out[option] = value
        return out

    def note_secrets(self, kind, name, team, options):
        if options:
            self.secrets.append({"kind": kind, "name": name, "team": self.teams.get(team), "options": options})

    def owner(self, team):
        return {"team": self.teams[team]} if team in self.teams else {}

    # --- kinds -------------------------------------------------------------------------------------------------

    def organizations(self):
        if self.team is not None:
            return []
        org = next(x for x in self.module.objects("organization") if x["id"] == self.org)
        fields = {**self.options("organization", org, None), **self.options("organization_defaults", org, None)}
        return [{"name": org["name"], **fields}]

    def zones(self):
        """The installation's worker zones, with the whole organization's export."""
        if self.team is not None:
            return []
        return [{"name": x["name"], **self.options("zone", x, None)} for x in self.module.objects("zone")]

    def team_list(self):
        out = []
        for x in self.all("team"):
            if self.team in (None, x["id"]):
                fields = {**self.options("team", x, x["id"]), **self.options("team_defaults", x, x["id"])}
                out.append({"name": x["name"], **fields})
        return out

    def user_groups(self):
        if self.team is not None:
            return []
        out = []
        for x in self.all("user_group"):
            members = self.module.client.get(f"/groups/{x['id']}/members")
            names = sorted(y["username"] for y in members if y["source"] == "local")
            out.append(
                {"name": x["name"], **self.options("user_group", x, None), **({"members": names} if names else {})}
            )
        return out

    def owned(self, kind):
        out = []
        for x in self.mine(kind):
            entry = {"name": x["name"], **self.owner(x["team_id"]), **self.options(kind, x, x["team_id"])}
            flags = {o: f.flag for o, f in FIELDS[kind].items() if f.secret}
            hidden = [o for o, flag in flags.items() if x.get(flag)]
            if kind == "credential" and x["environment"]:
                hidden.append("environment")
            self.note_secrets(kind, x["name"], x["team_id"], hidden)
            out.append(entry)
        return out

    def gateways(self):
        """Those that others are reached through, and a group's members, come first."""
        todo = {x["id"]: x for x in self.mine("gateway")}
        done = []
        while todo:
            ready = [
                x for x in todo.values() if x["via_id"] not in todo and not set(x.get("member_ids") or []) & todo.keys()
            ] or list(todo.values())
            for x in ready:
                done.append(x)
                del todo[x["id"]]
        return [
            {"name": x["name"], **self.owner(x["team_id"]), **self.options("gateway", x, x["team_id"])} for x in done
        ]

    def _in_inventories(self, what):
        for inventory in self.mine("inventory"):
            place = {"inventory": inventory["name"], **self.owner(inventory["team_id"])}
            path = f"/inventories/{inventory['id']}/{what}"
            for x in self.module.objects(f"inventory_{what[:-1]}", path):
                yield place, inventory["team_id"], x

    def inventory_sources(self):
        out, position = [], {}
        for place, team, x in self._in_inventories("sources"):
            key = x["inventory_id"]
            position[key] = position.get(key, 0) + 1
            fields = self.options("inventory_source", x, team)
            out.append({"name": x["name"], **place, **fields, "position": position[key]})
        return out

    def inventory_hosts(self):
        """Those made by hand, and what was set by hand for the others."""
        out = []
        for place, team, x in self._in_inventories("hosts"):
            fields = self.options("inventory_host", x, team)
            if x["sources"]:
                fields = {k: v for k, v in fields.items() if k in ("credential", "gateway", "zone", "enabled")}
            if x.get("host_request_token"):
                fields["host_request_token"] = "present"
            if x["sources"] and not fields:
                continue
            out.append({"name": x["name"], **place, **fields})
        return out

    def inventory_groups(self):
        out = []
        for place, team, x in self._in_inventories("groups"):
            fields = self.options("inventory_group", x, team)
            if x["sources"]:
                for key in ("hosts", "children"):
                    fields[key] = [y for y in x[key] if y not in x[f"sourced_{key}"]]
                fields = {k: v for k, v in fields.items() if v and k not in ("variables", "priority")}
                if not fields:
                    continue
            out.append({"name": x["name"], **place, **fields})
        return self._children_first(out)

    @staticmethod
    def _children_first(groups):
        todo, done = list(groups), []
        while todo:
            waiting = {(x["inventory"], x.get("team"), x["name"]) for x in todo}
            ready = [
                x for x in todo if not any((x["inventory"], x.get("team"), c) in waiting for c in x.get("children", ()))
            ] or todo
            done += ready
            todo = [x for x in todo if x not in ready]
        return done

    def folders(self):
        return [
            {"path": "/".join(x["path"]), **self.owner(x["team_id"])}
            for x in self.module.objects("folder", organization=self.org)
            if self.team in (None, x["team_id"])
        ]

    def templates(self):
        out = []
        for x in self.module.objects("template", organization=self.org):
            if self.team not in (None, x["team_id"]):
                continue
            folder = {"folder": "/".join(x["folder_path"])} if x["folder_path"] else {}
            fields = self.options("template", x, x["team_id"])
            if settings := self.host_requests(x):
                fields["host_requests"] = settings
            defaults = [f"survey_password_defaults.{y}" for y in x.get("survey_password_defaults") or []]
            self.note_secrets("template", "/".join([*x["folder_path"], x["name"]]), x["team_id"], defaults)
            out.append({"name": x["name"], **self.owner(x["team_id"]), **folder, **fields})
        return out

    def host_requests(self, template):
        """A template's host request settings that aren't a new template's."""
        found = self.module.client.get(f"/templates/{template['id']}/host-requests")
        if found["ca_id"]:
            found["ca"] = self.name_of("credential", found["ca_id"], template["team_id"])
        keys = ("auth", "ca", "match", "reported_address")
        return {k: found[k] for k in keys if found.get(k) != HOST_REQUESTS.get(k)}

    def path_of(self, scope_type, id):
        """(name or path, team's name) of a place, None if it isn't to be exported."""
        if scope_type == "organization":
            return None if self.team else (None, None)
        if scope_type == "team":
            return (self.teams.get(id), None) if self.team in (None, id) else None
        kind = scope_type
        for x in self.module.objects(kind, organization=self.org):
            if x["id"] == id and self.team in (None, x["team_id"]):
                name = x["name"]
                if kind == "folder":
                    name = "/".join(x["path"])
                elif kind == "template":
                    name = "/".join([*x["folder_path"], x["name"]])
                return name, self.teams.get(x["team_id"])
        return None

    def schedules(self):
        out = []
        for x in self.module.objects("schedule"):
            if x["organization_id"] != self.org:
                continue
            team = x["team_id"]
            if x["target_type"] == "inventory_source":
                place = self.path_of("inventory", x["inventory_id"])
                target = place and {"inventory": place[0], "inventory_source": x["target_name"]}
            else:
                place = self.path_of(x["target_type"], x["target_id"])
                target = place and {x["target_type"]: place[0]}
            if place is None:
                continue
            entry = {"name": x["name"], **target, **({"team": place[1]} if place[1] else {})}
            entry.update(self.options("schedule", x, team))
            entry["rule"] = {k: v for k, v in x["rule"].items() if v not in (None, [])}
            if x["target_type"] == "template":
                entry.update(self.options("choices", x["choices"], team))
                if x["survey"]:
                    entry["survey"] = x["survey"]
                if x["secret_var_names"]:
                    options = [f"survey.{y}" for y in x["secret_var_names"]]
                    self.note_secrets("schedule", x["name"], team, options)
            out.append(entry)
        return out

    def webhook_secrets(self):
        """Their names, sources and credentials: Glodrik never shows a secret again."""
        out = []
        for x in self.mine("project"):
            for y in self.module.client.get(f"/projects/{x['id']}/webhook-secrets")["secrets"]:
                out.append({"name": y["name"], "project": x["name"], **self.owner(x["team_id"])})
        for x in self.module.objects("template", organization=self.org):
            if self.team not in (None, x["team_id"]):
                continue
            path = "/".join([*x["folder_path"], x["name"]])
            for y in self.module.client.get(f"/templates/{x['id']}/webhook-secrets")["secrets"]:
                entry = {"name": y["name"], "template": path, **self.owner(x["team_id"])}
                if y["source"] != "generic":
                    entry["source"] = y["source"]
                if y["credential_id"]:
                    entry["credential"] = self.name_of("credential", y["credential_id"], x["team_id"])
                out.append(entry)
        return out

    def _scopes(self, kinds):
        """(type, ID) of every place to export."""
        yield from (("team", x) for x in self.teams if self.team in (None, x))
        if self.team is None:
            yield "organization", self.org
        for kind in kinds:
            for x in self.module.objects(kind, organization=self.org):
                if self.team in (None, x["team_id"]):
                    yield kind, x["id"]

    def _scope_options(self, scope_type, id):
        name, team = self.path_of(scope_type, id)
        out = {"scope_type": scope_type}
        if name:
            out["scope_name"] = name
        if team:
            out["scope_team"] = team
        return out

    def subscriptions(self):
        kinds = ("folder", "template", "project", "inventory", "namespace", "remote_source")
        out = []
        for scope_type, id in self._scopes(kinds):
            found = self.module.client.get("/notification-subscriptions", scope_type=scope_type, scope_id=id)
            for x in found:
                options = self._scope_options(scope_type, id)
                team = (
                    id
                    if scope_type == "team"
                    else next((k for k, v in self.teams.items() if v == options.get("scope_team")), None)
                )
                notifier = self.name_of("notifier", x["notifier_id"], team)
                out.append({"notifier": notifier, **options, "events": x["events"]})
        return out

    def grants(self):
        kinds = (
            "folder",
            "template",
            "credential",
            "gateway",
            "inventory",
            "project",
            "execution_environment",
            "namespace",
        )
        out = []
        for scope_type, id in self._scopes(kinds):
            for x in self.module.client.get("/grants", scope_type=scope_type, scope_id=id):
                if x["grantee_team_id"]:
                    who = {"share_with": x["grantee_team_name"]}
                elif x["group_id"]:
                    who = {"group": x["group_name"], "role": x["role"]}
                else:
                    who = {"user": x["username"], "role": x["role"]}
                if x.get("removes"):
                    who["removes"] = x["removes"]
                out.append({**self._scope_options(scope_type, id), **who})
        return out
