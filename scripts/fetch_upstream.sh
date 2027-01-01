#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
source upstream.lock
revision="${1:?source SHA required}"
dir="${2:?empty checkout directory required}"
[[ "$revision" =~ ^[0-9a-f]{40}$ ]] || { echo "Expected a full source SHA" >&2; exit 2; }
mkdir -p "$dir"
[[ -z "$(ls -A "$dir")" ]] || { echo "Checkout directory is not empty" >&2; exit 2; }
git -C "$dir" init -q
git -C "$dir" remote add origin "$UPSTREAM_REPOSITORY"
git -C "$dir" -c protocol.version=2 fetch --depth=1 --filter=blob:none origin "$revision"
git -C "$dir" sparse-checkout init --no-cone
python3 - <<'PY' > "$dir/.git/info/sparse-checkout"
import sys
sys.path.insert(0, "scripts")
from apply_overlay import EDITED
for path in EDITED:
    print("/" + path)
PY
git -C "$dir" checkout -q --detach FETCH_HEAD
