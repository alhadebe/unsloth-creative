#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
case "${UNSLOTH_STUDIO_PASSWORD_STATE:-generated}" in
    stored) echo "Studio login: unsloth (existing password)"; exit 0 ;;
    initial) echo "Studio login: unsloth (initial password supplied at launch)"; exit 0 ;;
esac
file="${UNSLOTH_STUDIO_HOME:-/opt/unsloth-studio}/auth/.bootstrap_password"
for ((i=0; i<600; i++)); do
    if [[ -s "$file" ]] && unsloth-studio-run --initialized; then
        printf 'Studio first-login username: unsloth\nTemporary password: %s\nChange it on first sign in.\n' "$(tr -d '\r\n' < "$file")"
        exit 0
    fi
    sleep 1
done
echo "Initial password not yet available; check the Studio logs." >&2
