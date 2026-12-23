#!/usr/bin/python
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
module: credential
short_description: Manage credentials
version_added: "1.0.0"
description:
  - Creates, changes and removes credentials in Glodrik.
author:
  - René Koch (@scrat14)
options:
  kind:
    description:
      - What it's for; needed for a new credential. It can't change later.
      - >-
        V(ssh): a machine credential for hosts, also for Windows; V(scm): source control, for git projects;
        V(vault): an Ansible Vault password; V(galaxy): a Galaxy server or Automation Hub; V(registry): a container
        registry; V(environment): environment variables and files for jobs; V(proxy): a proxy server; V(ca): CA
        certificates; V(netbox), V(foreman), V(aws), V(checkmk): inventory sources; V(smtp) and V(entra):
        notifications.
    type: str
    choices:
      - ssh
      - scm
      - vault
      - galaxy
      - registry
      - environment
      - proxy
      - ca
      - netbox
      - foreman
      - aws
      - checkmk
      - smtp
      - entra
  username:
    description:
      - The username; for V(vault) the vault ID, for V(aws) the access key ID, for V(entra) the client ID.
    type: str
  url:
    description:
      - The server's URL, for the kinds that have one. For V(entra), the tenant's authority.
    type: str
  auth_url:
    description:
      - >-
        For V(galaxy): Automation Hub's SSO token URL.
    type: str
  password:
    description:
      - The password; also the token, the vault password, the secret access key or the client secret, depending on
        O(kind).
    type: str
  ssh_private_key:
    description:
      - >-
        For V(ssh) and V(scm): the private key.
    type: str
  ssh_key_passphrase:
    description:
      - The private key's passphrase.
    type: str
  become_password:
    description:
      - >-
        For V(ssh): the password for privilege escalation.
    type: str
  client_certificate:
    description:
      - >-
        For Windows: a client certificate with its private key, in PEM format.
    type: str
  ask_at_launch:
    description:
      - >-
        For V(ssh): the secrets that each launch by hand enters instead of storing them (needs Glodrik 0.2.3 or
        later). Leave them out of the other options; a stored one is removed. Schedules, webhooks, host requests and
        test runs can't launch jobs that use the credential. Enter them with M(glodrik.platform.job_launch)'s
        O(glodrik.platform.job_launch#module:credential_secrets).
    type: list
    elements: str
    choices:
      - password
      - become_password
      - ssh_key_passphrase
  certificates:
    description:
      - >-
        CA certificates in PEM format: what a V(ca) credential holds, and for V(smtp) and Windows the CAs of the
        server's certificate.
    type: str
  platform:
    description:
      - >-
        For V(ssh): what the hosts run. Glodrik takes V(unix) for a new credential.
    type: str
    choices:
      - unix
      - windows
  connection:
    description:
      - >-
        For V(ssh): how its hosts are connected to. It replaces all connection settings.
    type: dict
    suboptions:
      type:
        description:
          - >-
            For Windows: the connection plugin.
        type: str
        choices:
          - psrp
          - winrm
          - ssh
      port:
        description:
          - The port.
        type: int
      protocol:
        description:
          - >-
            For WinRM: HTTPS or HTTP.
        type: str
        choices:
          - https
          - http
      auth:
        description:
          - >-
            For WinRM: how to sign in.
        type: str
        choices:
          - negotiate
          - kerberos
          - ntlm
          - credssp
          - basic
          - certificate
      cert_validation:
        description:
          - Whether to check the hosts' certificates.
        type: bool
      message_encryption:
        description:
          - >-
            For WinRM: whether messages are encrypted besides TLS.
        type: str
        choices:
          - auto
          - always
          - never
      shell_type:
        description:
          - >-
            For SSH to Windows: OpenSSH's default shell on the hosts.
        type: str
        choices:
          - cmd
          - powershell
      domain_controllers:
        description:
          - >-
            For Kerberos: the domain controllers to ask for tickets. Without them, DNS is asked.
        type: list
        elements: str
  environment:
    description:
      - >-
        For V(environment): the variables and files. The list replaces all entries.
    type: list
    elements: dict
    suboptions:
      name:
        description:
          - The environment variable's name.
        type: str
        required: true
      value:
        description:
          - Its value, or the file's content. Without it, the entry keeps the value it has.
        type: str
      file:
        description:
          - Whether O(environment[].value) is a file's content. The variable then has the file's path.
        type: bool
        default: false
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
  - glodrik.platform.owner
  - glodrik.platform.secrets
attributes:
  check_mode:
    support: full
  diff_mode:
    support: full
"""

EXAMPLES = r"""
- name: A machine credential with a private key
  glodrik.platform.credential:
    organization: Platform
    team: Linux
    name: Ansible SSH key
    kind: ssh
    username: ansible
    ssh_private_key: "{{ lookup('ansible.builtin.file', '~/.ssh/ansible') }}"

- name: A Windows login with Kerberos
  glodrik.platform.credential:
    organization: Platform
    team: Windows
    name: Windows servers
    kind: ssh
    platform: windows
    username: ansible@example.com
    password: "{{ windows_password }}"
    connection:
      type: psrp
      auth: kerberos

- name: A login whose password each launch enters
  glodrik.platform.credential:
    organization: Platform
    team: Linux
    name: Admin login
    kind: ssh
    username: admin
    ask_at_launch:
      - password
      - become_password

- name: A token for git, left alone once it's there
  glodrik.platform.credential:
    organization: Platform
    name: GitLab token
    kind: scm
    username: oauth2
    password: "{{ gitlab_token }}"
    update_secrets: false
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

from ansible_collections.glodrik.platform.plugins.module_utils.kinds import FIELDS
from ansible_collections.glodrik.platform.plugins.module_utils.module import OWNER, SECRETS, GlodrikModule


def work(module):

    def prepare(existing, wanted, secrets):
        module.need(existing, "kind")
        # PEM certificates come back without spaces around them, and some URLs without the slash at the end.
        for key in ("certificates", "url", "auth_url"):
            have = existing.get(key) if existing else None
            if have and wanted.get(key) and have.strip().rstrip("/") == wanted[key].strip().rstrip("/"):
                wanted[key] = have
        entries = wanted.pop("environment", None)
        if entries is None:
            return
        values = any(x.get("value") is not None for x in entries)
        if existing is None:
            secrets["environment"] = entries
            return
        have = {(x["name"], x["file"]) for x in existing["environment"] or ()}
        existing["has_environment"] = have == {(x["name"], x["file"]) for x in entries}
        if values or not existing["has_environment"]:
            secrets["environment"] = entries

    flags = {k: f.flag for k, f in FIELDS["credential"].items() if f.secret}
    return module.manage_owned("credential", prepare, flags={**flags, "environment": "has_environment"})


def main():
    module = GlodrikModule(
        argument_spec={
            **SECRETS,
            **OWNER,
            "kind": {
                "type": "str",
                "choices": [
                    "ssh",
                    "scm",
                    "vault",
                    "galaxy",
                    "registry",
                    "environment",
                    "proxy",
                    "ca",
                    "netbox",
                    "foreman",
                    "aws",
                    "checkmk",
                    "smtp",
                    "entra",
                ],
            },
            "username": {"type": "str"},
            "url": {"type": "str"},
            "auth_url": {"type": "str"},
            "password": {"type": "str", "no_log": True},
            "ssh_private_key": {"type": "str", "no_log": True},
            "ssh_key_passphrase": {"type": "str", "no_log": True},
            "become_password": {"type": "str", "no_log": True},
            "client_certificate": {"type": "str", "no_log": True},
            "ask_at_launch": {
                "type": "list",
                "elements": "str",
                "choices": ["password", "become_password", "ssh_key_passphrase"],
            },
            "certificates": {"type": "str"},
            "platform": {"type": "str", "choices": ["unix", "windows"]},
            "connection": {
                "type": "dict",
                "options": {
                    "type": {"type": "str", "choices": ["psrp", "winrm", "ssh"]},
                    "port": {"type": "int"},
                    "protocol": {"type": "str", "choices": ["https", "http"]},
                    "auth": {
                        "type": "str",
                        "choices": ["negotiate", "kerberos", "ntlm", "credssp", "basic", "certificate"],
                    },
                    "cert_validation": {"type": "bool"},
                    "message_encryption": {"type": "str", "choices": ["auto", "always", "never"]},
                    "shell_type": {"type": "str", "choices": ["cmd", "powershell"]},
                    "domain_controllers": {"type": "list", "elements": "str"},
                },
            },
            "environment": {
                "type": "list",
                "elements": "dict",
                "options": {
                    "name": {"type": "str", "required": True},
                    "value": {"type": "str", "no_log": True},
                    "file": {"type": "bool", "default": False},
                },
            },
            "state": {"type": "str", "default": "present", "choices": ["present", "absent"]},
        },
    )
    module.run(work)


if __name__ == "__main__":
    main()
