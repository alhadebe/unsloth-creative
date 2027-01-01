#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-only
set -euo pipefail
cd "$(dirname "$0")/.."
source upstream.lock
tracking="${UPSTREAM_IMAGE:-$TRACK_IMAGE}"
tag="${IMAGE_TAG:-unsloth-creative:dev}"
# Docker Hub is our only supported source for the base.
if [[ ! "$tracking" =~ ^(docker.io/)?unsloth/unsloth(:[A-Za-z0-9_.-]+|@sha256:[a-f0-9]{64})$ ]]; then
    echo "UPSTREAM_IMAGE must be an official Unsloth Docker Hub tag or digest" >&2
    exit 2
fi
# Resolve the manifest without pulling a second mutable tag.
if [[ "$tracking" == *@sha256:* ]]; then
    immutable="$tracking"
else
    digest="$(docker buildx imagetools inspect "$tracking" | awk '/^Digest:/ && !found {print $2; found=1}')"
    [[ "$digest" =~ ^sha256:[a-f0-9]{64}$ ]] || { echo "Unable to resolve base image digest" >&2; exit 1; }
    immutable="unsloth/unsloth@$digest"
fi
docker pull --platform linux/amd64 "$immutable"
label="$(docker image inspect "$immutable" --format '{{index .Config.Labels "org.opencontainers.image.revision"}}')"
revision="${UPSTREAM_COMMIT:-$label}"
if [[ ! "$revision" =~ ^[0-9a-f]{40}$ ]]; then
    echo "Base does not provide a usable upstream revision; set UPSTREAM_COMMIT to its exact source SHA." >&2; exit 1
fi
if [[ "$label" =~ ^[0-9a-f]{40}$ && "$label" != "$revision" ]]; then
    echo "Base image revision $label differs from requested $revision; refusing mismatched build." >&2; exit 1
fi
overlay_revision="$(git rev-parse HEAD)"
if [[ -n "$(git status --porcelain --untracked-files=normal)" ]]; then
    echo "Commit local changes before building so the source revision is reproducible." >&2; exit 1
fi
dir="$(mktemp -d)"
trap 'rm -rf "$dir"' EXIT
bash scripts/fetch_upstream.sh "$revision" "$dir"
python3 scripts/prepare_build.py "$dir" --base-image "$immutable" --commit "$revision" --overlay-commit "$overlay_revision"
echo "Building $tag from $immutable (upstream $revision)"
docker build --platform linux/amd64 --file docker/Dockerfile \
    --build-arg BASE_IMAGE="$immutable" \
    --build-arg UPSTREAM_COMMIT="$revision" \
    --build-arg OVERLAY_COMMIT="$overlay_revision" \
    --tag "$tag" .
