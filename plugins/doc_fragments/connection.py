# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations


class ModuleDocFragment:
    DOCUMENTATION = r"""
options:
  glodrik_url:
    description:
      - Glodrik's address, such as V(https://glodrik.example.com).
      - If it's not set, the environment variable E(GLODRIK_URL) is used.
    type: str
  glodrik_token:
    description:
      - A personal API token. The module has the permissions of the token's user.
      - If it's not set, the environment variable E(GLODRIK_TOKEN) is used.
    type: str
  glodrik_username:
    description:
      - The user to sign in as if there is no O(glodrik_token), such as for the first run after the installation.
      - If it's not set, the environment variable E(GLODRIK_USERNAME) is used.
    type: str
  glodrik_password:
    description:
      - The password of O(glodrik_username).
      - If it's not set, the environment variable E(GLODRIK_PASSWORD) is used.
    type: str
  validate_certs:
    description:
      - Whether to check Glodrik's TLS certificate.
      - If it's not set, the environment variable E(GLODRIK_VALIDATE_CERTS) is used.
    type: bool
    default: true
  ca_path:
    description:
      - A PEM file with the CA certificates to trust, besides the system's.
      - If it's not set, the environment variable E(GLODRIK_CA_FILE) is used.
    type: path
  timeout:
    description:
      - How many seconds to wait for an answer.
    type: int
    default: 30
attributes:
  check_mode:
    description: Can run in C(check_mode) and return changed status prediction without modifying target.
  diff_mode:
    description: Will return details on what has changed (or possibly needs changing in C(check_mode)), when in diff
      mode.
notes:
  - The modules talk to Glodrik's API. Run them on the control node, with C(delegate_to=localhost) or
    C(connection=local).
  - Set the connection once for all modules with C(module_defaults) and the group C(group/glodrik.platform.glodrik).
"""
