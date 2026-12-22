#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 René Koch
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Configures an organization "Collection test" in the Glodrik of GLODRIK_URL with one object of each kind, checks
# that doing it again changes nothing, that its export is the same configuration, and removes it.
# GLODRIK_TOKEN is the token of a system administrator. Not for a Glodrik in use.
set -euo pipefail
cd "$(dirname "$0")"
: "${GLODRIK_URL:?}" "${GLODRIK_TOKEN:?}"

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

play() {
    echo "== $*"
    ansible-playbook -i localhost, -c local "$@" >"$work/log" 2>&1 || { cat "$work/log"; exit 1; }
    tail -n 2 "$work/log"
}

unchanged() {
    play "$@"
    grep -q 'changed=0 ' "$work/log" || { cat "$work/log"; echo "changed something"; exit 1; }
}

play configure.yml --check
play configure.yml
unchanged configure.yml -e test_again=true
unchanged export.yml -e "test_directory=$work"
play remove.yml
unchanged remove.yml
