# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
# GNU General Public License v3.0+ (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations


class ModuleDocFragment:
    DOCUMENTATION = r"""
options:
  organization:
    description:
      - The name of the organization it's in.
    type: str
    required: true
  team:
    description:
      - The name of the team that owns it. Without it, the organization itself does.
    type: str
  name:
    description:
      - Its name. The owner has only one of this name.
    type: str
    required: true
  new_name:
    description:
      - Renames it. If there is none named O(name), the one with this name is used.
    type: str
  new_team:
    description:
      - Moves it to this team of the organization; an empty text to the organization itself.
    type: str
"""
