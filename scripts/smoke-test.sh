#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
# Local smoke test; use GPU=1 on the real server. Does not download any models.
set -euo pipefail
image="${IMAGE_TAG:-unsloth-creative:dev}"
name="creative-smoke-$$"
args=()
if [[ "${GPU:-0}" == 1 ]]; then
    args+=(--gpus all)
else
    args+=(-e UNSLOTH_IMAGE_ALLOW_CPU=1)
fi
cleanup() {
    docker logs --tail 100 "$name" 2>/dev/null | sed -E '/[Tt]emporary password|[Ii]nitial password/d' || true
    docker rm -f -v "$name" >/dev/null 2>&1 || true
}
trap cleanup EXIT
docker run -d --name "$name" "${args[@]}" --ipc=host -p 127.0.0.1::8000 \
    -e UNSLOTH_STUDIO_PASSWORD="CreativeSmokeTest-$(date +%s)-$$" "$image"
port="$(docker port "$name" 8000/tcp | sed -n 's/^127\.0\.0\.1://p' | head -1)"
url="http://127.0.0.1:$port"
ready=0
for ((i=0; i<180; i++)); do
    if curl -fsS --max-time 5 "$url/api/health" >/dev/null 2>&1; then ready=1; break; fi
    sleep 5
done
[[ "$ready" == 1 ]] || { echo "Studio not healthy" >&2; exit 1; }
curl -fsS "$url/" | grep '<html' >/dev/null
for path in /api/train /api/data-recipe /v1/chat/completions /v1/responses /v1/messages; do
    status="$(curl -sS -o /dev/null -w '%{http_code}' -X POST "$url$path")"
    [[ "$status" == 404 ]] || { echo "$path unexpectedly returned $status" >&2; exit 1; }
done
docker exec "$name" test -s /usr/share/unsloth-creative/build-info.json
docker exec "$name" supervisorctl status studio
echo "Studio startup and feature guard smoke test passed. Media generation still needs manual GPU tests."
