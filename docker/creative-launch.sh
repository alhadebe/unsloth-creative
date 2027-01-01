#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
export UNSLOTH_STUDIO_PORT="${UNSLOTH_STUDIO_PORT:-8000}"
export UNSLOTH_STUDIO_HOME="${UNSLOTH_STUDIO_HOME:-/opt/unsloth-studio}"
export UNSLOTH_STUDIO_SHUTDOWN_STOP_TIMEOUT_S="${UNSLOTH_STUDIO_SHUTDOWN_STOP_TIMEOUT_S:-120}"
if ! [[ "$UNSLOTH_STUDIO_SHUTDOWN_STOP_TIMEOUT_S" =~ ^[0-9]{1,5}$ ]]; then
    echo "Invalid UNSLOTH_STUDIO_SHUTDOWN_STOP_TIMEOUT_S" >&2; exit 2
fi
export UNSLOTH_STUDIO_STOP_WAIT_S="$(( 10#$UNSLOTH_STUDIO_SHUTDOWN_STOP_TIMEOUT_S + 30 ))"
export UNSLOTH_STUDIO_INITIAL_PASSWORD_FILE="${UNSLOTH_STUDIO_INITIAL_PASSWORD_FILE:-/run/unsloth/studio-initial-password}"
if ! [[ "$UNSLOTH_STUDIO_PORT" =~ ^[1-9][0-9]{0,4}$ ]] || (( UNSLOTH_STUDIO_PORT > 65535 )); then
    echo "Invalid UNSLOTH_STUDIO_PORT" >&2; exit 2
fi
mkdir -p /workspace /run/unsloth
# Preserve the upstream Docker attribution check (the base assets are unchanged).
/opt/unsloth-venv/bin/python -m unsloth_branding --verify
rm -f "$UNSLOTH_STUDIO_INITIAL_PASSWORD_FILE"
if unsloth-studio-run --stored; then
    export UNSLOTH_STUDIO_PASSWORD_STATE=stored
elif [[ -n "${UNSLOTH_STUDIO_PASSWORD:-}" ]]; then
    (umask 077; printf '%s' "$UNSLOTH_STUDIO_PASSWORD" > "$UNSLOTH_STUDIO_INITIAL_PASSWORD_FILE")
    export UNSLOTH_STUDIO_PASSWORD_STATE=initial
else
    export UNSLOTH_STUDIO_PASSWORD_STATE=generated
fi
unset UNSLOTH_STUDIO_PASSWORD JUPYTER_PASSWORD
echo "Unsloth Creative (unofficial) -> http://localhost:$UNSLOTH_STUDIO_PORT"
exec supervisord -c /etc/supervisor/supervisord.conf
