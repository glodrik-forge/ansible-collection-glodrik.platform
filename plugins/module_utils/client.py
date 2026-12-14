# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
"""Glodrik's API over HTTP, for the modules and the lookup plugin."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode

from ansible.module_utils.common.text.converters import to_native
from ansible.module_utils.urls import open_url


class GlodrikError(Exception):
    """A request that failed; status is the HTTP status, None if there was no answer."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def _detail(body):
    """FastAPI's error: a text, or a list of problems with where they are."""
    try:
        detail = json.loads(body)["detail"]
    except (ValueError, KeyError, TypeError):
        return to_native(body, errors="surrogate_or_replace").strip()[:500]
    if not isinstance(detail, list):
        return to_native(detail)
    lines = []
    for problem in detail:
        if not isinstance(problem, dict):
            lines.append(to_native(problem))
            continue
        where = problem.get("path") or ".".join(str(x) for x in problem.get("loc", ()) if x != "body")
        message = problem.get("message") or problem.get("msg") or "invalid"
        lines.append(f"{where}: {message}" if where else message)
    return "; ".join(lines)


class Client:
    def __init__(self, url, token=None, username=None, password=None, validate_certs=True, ca_path=None, timeout=30):
        if not url:
            raise GlodrikError("glodrik_url is missing: set it or the environment variable GLODRIK_URL")
        if not url.startswith(("https://", "http://")):
            raise GlodrikError(f"glodrik_url must start with https:// or http://, not {url!r}")
        if not token and not (username and password):
            raise GlodrikError(
                "glodrik_token is missing: set it (or GLODRIK_TOKEN), or glodrik_username and glodrik_password"
            )
        self.url = url.rstrip("/")
        self.validate_certs, self.ca_path, self.timeout = validate_certs, ca_path, timeout
        self.token, self._session = token, False
        if not token:
            self.token = self.request("POST", "/session", {"username": username, "password": password})["token"]
            self._session = True

    def close(self):
        """Ends the session of a login with username and password."""
        if self._session:
            self._session = False
            try:
                self.request("DELETE", "/session")
            except GlodrikError:
                pass

    def request(self, method, path, data=None, params=None, body=None, with_status=False):
        """The decoded answer (None without one). data is sent as JSON, body as it is."""
        url = f"{self.url}/api{path}"
        params = {k: v for k, v in (params or {}).items() if v is not None}
        if params:
            url += "?" + urlencode(params, doseq=True)
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if data is not None:
            body = json.dumps(data).encode()
            headers["Content-Type"] = "application/json"
        elif body is not None:
            headers["Content-Type"] = "application/octet-stream"
        try:
            answer = open_url(
                url,
                method=method,
                data=body,
                headers=headers,
                validate_certs=self.validate_certs,
                ca_path=self.ca_path,
                timeout=self.timeout,
                http_agent="glodrik.platform",
                follow_redirects="safe",
            )
            status, text = answer.getcode(), answer.read()
        except HTTPError as e:
            raise GlodrikError(f"{method} {path}: {_detail(e.read())} (HTTP {e.code})", e.code) from None
        except (URLError, OSError, ValueError) as e:
            reason = getattr(e, "reason", None) or e
            raise GlodrikError(f"{method} {url}: {to_native(reason)}") from None
        try:
            decoded = json.loads(text) if text else None
        except ValueError:
            raise GlodrikError(f"{method} {url} didn't answer with JSON: is this Glodrik's URL?") from None
        return (decoded, status) if with_status else decoded

    def get(self, path, **params):
        return self.request("GET", path, params=params)

    def post(self, path, data=None):
        return self.request("POST", path, data if data is not None else {})

    def patch(self, path, data):
        return self.request("PATCH", path, data)

    def delete(self, path):
        return self.request("DELETE", path)
