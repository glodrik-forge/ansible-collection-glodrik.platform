# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

DOCUMENTATION = r"""
name: api
short_description: Read from Glodrik's API
version_added: "1.0.0"
description:
  - Returns what Glodrik's API answers to a GET request.
author:
  - René Koch (@scrat14)
options:
  _terms:
    description:
      - The paths to read, such as V(templates) or V(jobs/<id>/hosts).
    type: list
    elements: str
    required: true
  query:
    description:
      - The parameters of the query.
    type: dict
    default: {}
  glodrik_url:
    description:
      - Glodrik's address, such as V(https://glodrik.example.com).
    type: str
    env:
      - name: GLODRIK_URL
    vars:
      - name: glodrik_platform_url
  glodrik_token:
    description:
      - A personal API token.
    type: str
    env:
      - name: GLODRIK_TOKEN
    vars:
      - name: glodrik_platform_token
  glodrik_username:
    description:
      - The user to sign in as if there is no O(glodrik_token).
    type: str
    env:
      - name: GLODRIK_USERNAME
    vars:
      - name: glodrik_platform_username
  glodrik_password:
    description:
      - The password of O(glodrik_username).
    type: str
    env:
      - name: GLODRIK_PASSWORD
    vars:
      - name: glodrik_platform_password
  validate_certs:
    description:
      - Whether to check Glodrik's TLS certificate.
    type: bool
    default: true
    env:
      - name: GLODRIK_VALIDATE_CERTS
    vars:
      - name: glodrik_platform_validate_certs
  ca_path:
    description:
      - A PEM file with the CA certificates to trust, besides the system's.
    type: path
    env:
      - name: GLODRIK_CA_FILE
    vars:
      - name: glodrik_platform_ca_path
  timeout:
    description:
      - How many seconds to wait for an answer.
    type: int
    default: 30
"""

EXAMPLES = r"""
- name: Show the names of all templates
  ansible.builtin.debug:
    msg: "{{ query('glodrik.platform.api', 'templates') | flatten | map(attribute='name') }}"

- name: Show the latest failed jobs of a team
  ansible.builtin.debug:
    msg: "{{ lookup('glodrik.platform.api', 'job-runs', query={'status': 'failed', 'limit': 10}) }}"
"""

RETURN = r"""
_raw:
  description: One answer for each path.
  type: list
  elements: raw
"""

from ansible.errors import AnsibleLookupError
from ansible.plugins.lookup import LookupBase
from ansible_collections.glodrik.platform.plugins.module_utils.client import Client, GlodrikError


class LookupModule(LookupBase):
    def run(self, terms, variables=None, **kwargs):
        self.set_options(var_options=variables, direct=kwargs)
        client = None
        try:
            client = Client(
                self.get_option("glodrik_url"),
                self.get_option("glodrik_token"),
                self.get_option("glodrik_username"),
                self.get_option("glodrik_password"),
                self.get_option("validate_certs"),
                self.get_option("ca_path"),
                self.get_option("timeout"),
            )
            return [client.get("/" + term.strip("/"), **self.get_option("query")) for term in terms]
        except GlodrikError as e:
            raise AnsibleLookupError(str(e)) from None
        finally:
            if client is not None:
                client.close()
