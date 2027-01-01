# Unsloth Creative

An unofficial, self-hosted Creative edition of [Unsloth Studio](https://github.com/unslothai/unsloth), focused on image, video and audio creation.

**Status: v0.1.0 candidate.** This is a source overlay and reproducible Docker build, not an independent rewrite. Local overlay checks pass against the inspected upstream revision. A full Docker build, actual GPU media generation and public image distribution review are still required. No GHCR image or stable release is available yet.

## What this edition retains

- Upstream Images, Video and Audio workspaces: their model catalogs, parameters, generation, editing, and transcription when the installed engine and model support them.
- Media library, model hub/downloads, GPU and system monitoring, API monitoring, authentication and shared settings.
- Upstream CUDA, model management, native engines, media libraries, and storage implementation.

The interface opens in Images, with a dedicated creative navigation sidebar. The principal chat, training, data-recipe, export and agent workflows are hidden or rejected by the application policy. JupyterLab and SSH are not started and only the Studio web port is mapped. Some shared settings, keyboard commands and Hub entries may still reference noncreative features; the policy is not a security sandbox or an exhaustive backend allowlist.

This first edition **does not reduce the size of the upstream image or physically remove the training runtime**. That is intentional for v0.1: preserve the upstream-tested dependencies and first verify the creative application works end to end. A smaller inference-only image is a later milestone.

## Build and run on Ubuntu Server

Target: x86-64 Ubuntu Server, RTX 3090 (24 GB VRAM, Ampere SM 8.6), 80 GB system RAM. A compatible NVIDIA host driver, NVIDIA Container Toolkit, Docker Engine with Buildx, a recent Docker Compose plugin (supports `gpus: all`), Git, Python 3, sufficient Docker storage, and internet access for the base image and npm dependencies are required.

Verify your GPU and storage first:

```bash
nvidia-smi
docker info
docker buildx version
docker compose version
df -h / /media/storage
docker system df
```

The upstream image is large; the build may temporarily retain multiple image layers plus frontend dependencies. Ensure sufficient free space in Docker's actual data root. The data bind mounts below do not relocate Docker's image layers. Do not start concurrent GPU-heavy inference or training workloads when testing media generation.

```bash
git clone https://github.com/alhadebe/unsloth-creative.git
cd unsloth-creative

# While reviewing the initial PR, use its branch:
git switch creative/v0.1.0

# Build from the official upstream Studio image
bash scripts/build.sh

# Preserve models, authentication, settings and creative assets outside the image
sudo mkdir -p /media/storage/unsloth-creative/{data,workspace,huggingface}
cp .env.example .env
docker compose up -d
docker compose logs -f unsloth-creative
```

Sign in as `unsloth` using the startup credential in the Docker logs and change the temporary password on first login. Alternatively, set `UNSLOTH_STUDIO_PASSWORD` in the untracked `.env` before the first boot, then remove it from the file after initial setup. Keep that file private.

The example binds to `127.0.0.1:8010`; it does not expose the web service to your LAN by default. For a workstation, use an SSH tunnel:

```bash
ssh -L 8010:127.0.0.1:8010 al@YOUR_SERVER
```

Then open http://localhost:8010. For a Caddy container, attach both services to a shared private Docker network and reverse proxy to `unsloth-creative:8000`. Retain Studio authentication and TLS at your reverse proxy. If using a host-based Caddy, proxy to `127.0.0.1:8010`.

### Persistent storage

| Host directory (default) | Container | Purpose |
| --- | --- | --- |
| `/media/storage/unsloth-creative/data` | `/opt/unsloth-studio` | Studio state, auth, media, engine/cache state managed by upstream |
| `/media/storage/unsloth-creative/workspace` | `/workspace` | Workspace and user files |
| `/media/storage/unsloth-creative/huggingface` | `/workspace/.cache/huggingface` | Hugging Face downloads and cache |

The upstream entrypoint runs as root. The directories are writable by the container; avoid making the auth directory globally writable. Docker storage is independent of these mounts. Back up the data directory and workspace before switching images.

## Keeping upstream fixes

The repository contains only overlay code, build scripts, tests and configuration. It does not carry a duplicate copy of upstream Studio.

`scripts/build.sh`:

1. Resolves the official `unsloth/unsloth:studio` tag (or explicitly chosen digest) to an immutable registry digest.
2. Reads the base's Git revision label. If it is absent, supplies no guessed revision: you must set the exact source SHA via `UPSTREAM_COMMIT`.
3. Fetches just the six source files that need changes from that upstream commit.
4. Validates exact patch anchors and verifies their source-file SHA-256 hashes against the baked source inside the image.
5. Rebuilds the frontend in an intermediate stage and applies the backend overlay to a fresh copy of the same base.
6. Records upstream digest, upstream Git commit and our overlay Git commit in `/usr/share/unsloth-creative/build-info.json`.

An upstream source change that invalidates our patch will stop the build, not silently fall back to the full Studio UI.

To check a new upstream build without replacing your running image:

```bash
git pull --ff-only
IMAGE_TAG=unsloth-creative:candidate bash scripts/build.sh
GPU=1 IMAGE_TAG=unsloth-creative:candidate bash scripts/smoke-test.sh
```

The smoke test checks startup and feature policy only. After validating image, video and audio with representative models, change `CREATIVE_IMAGE=unsloth-creative:candidate` in `.env` and run `docker compose up -d`. Keep the old image tag until you have tested the new image. Do not use the upstream in-app updater: it could replace the overlay. Docker image builds manage updates instead.

For reproducibility, use a previous digest and exact source revision:

```bash
UPSTREAM_IMAGE=unsloth/unsloth@sha256:YOUR_DIGEST \
UPSTREAM_COMMIT=YOUR_UPSTREAM_GIT_SHA \
IMAGE_TAG=unsloth-creative:rebuild bash scripts/build.sh
```

(The digest and SHA above are placeholders from a previously recorded build.)

The daily GitHub Actions drift check validates the overlay against current upstream HEAD without touching this repository. The PR workflow validates the baseline pinned in `upstream.lock` and runs the Python checks. A manual Docker candidate workflow attempts build and CPU smoke test; hosted runner disk space may be inadequate for the large base image. Build on your server if so. These workflows do not automatically publish or promote images.

## GPU acceptance checklist

Use one model/workflow at a time on the 3090, select only models supported by the actual upstream engine, start with small sizes and short clips, and monitor VRAM and RAM with `nvidia-smi` and Studio Monitor. The 24 GB VRAM budget is not a guarantee of compatibility for every model.

- [ ] Docker build succeeds; generated frontend and source checks pass.
- [ ] Studio boots, logs in, preserves authentication after restart.
- [ ] Images: generate a small image, load result from Library.
- [ ] Audio: short TTS, transcription, and supported music or other audio generation using original test prompts.
- [ ] Video: short, low-resolution generation, playback and download.
- [ ] Model download/cache reuse and switching between media workflows.
- [ ] Training/chat navigation unavailable, principal excluded API requests rejected.
- [ ] No Jupyter or SSH services started; monitor for memory leaks and OOMs.
- [ ] Validate compatibility with the server's NVIDIA driver and reverse proxy.
- [ ] Review complete corresponding-source and dependency notices before distributing a public image.

## License and attribution

The Studio-derived overlay is GNU AGPLv3, matching upstream Studio (`LICENSE`). The upstream core is Apache-2.0 (`LICENSE.Apache-2.0`). Upstream copyright/attribution notices are preserved in the source, interface, and Docker distribution (`NOTICE.upstream`). We do not claim to be an official Unsloth product. Model weights and external engines may have their own licenses. Review the exact bundled dependencies and provide the complete corresponding source for any distributed modified AGPL image; the source repo and build provenance support that process but do not by themselves certify compliance. Upstream source is linked at the exact commit recorded in each build.

Built by the Unsloth team. Copyright 2026-Present the Unsloth team. Licensed under Apache 2.0 and GNU AGPLv3.
