# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations


class ModuleDocFragment:
    DOCUMENTATION = r"""
options:
  update_secrets:
    description:
      - Whether to set secrets again that are set already.
      - Glodrik never returns a secret, so the module can't tell whether it's the same. With V(true), a task with a
        secret always reports a change. With V(false), secrets are only set where there is none yet.
    type: bool
    default: true
"""
