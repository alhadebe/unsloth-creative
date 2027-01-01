# v0.1.0-rc.1 — source and test candidate

This candidate is intended for the owner's Ubuntu/RTX 3090 testing. It is not a stable release. Do not broaden package visibility before reviewing the full native-dependency and redistribution notices.

## Corresponding source and build provenance

- Upstream Unsloth source, pinned: https://github.com/unslothai/unsloth/tree/2131d1af1166610c0b9cca343802efc56b03f78d
- Original Docker build recipes: https://github.com/unslothai/unsloth/tree/2131d1af1166610c0b9cca343802efc56b03f78d/docker
- Official upstream image: `unsloth/unsloth@sha256:e2ad16c9b0dbc9edb764c89f022641758589f84445c016850051b778a6c02987`
- Candidate overlay source and scripts: https://github.com/alhadebe/unsloth-creative/tree/release/v0.1.0-rc.1
- In the container, `/usr/share/unsloth-creative/build-info.json` records the exact upstream digest, source commit, and overlay commit.
- The candidate Actions run retains a source archive of the overlay, exact build provenance, and installed-package inventory. The overlay repository is public; the exact Git commit is also identified by the OCI revision label.

The upstream AGPLv3, Apache-2.0 and Docker NOTICE files were compared with the versions at the pinned upstream source and match byte-for-byte. The original runtime, notices, JupyterLab attribution assets and runtime branding check remain intact; this edition does not start Jupyter or SSH. The Creative sidebar preserves the author, copyright and license notice and links to the corresponding source. The underlying native executables, CUDA distribution, firmware and dependencies may carry additional terms. This inventory and source information aid review; they do not certify every dependency's redistribution terms. Model weights have their own licenses and are not part of the Creative overlay.

## Rebuild

```bash
git clone https://github.com/alhadebe/unsloth-creative.git
cd unsloth-creative
git switch release/v0.1.0-rc.1
# For exact reproduction, checkout the overlay_commit from the published build-info.json.
UPSTREAM_IMAGE=unsloth/unsloth@sha256:e2ad16c9b0dbc9edb764c89f022641758589f84445c016850051b778a6c02987 \
UPSTREAM_COMMIT=2131d1af1166610c0b9cca343802efc56b03f78d \
IMAGE_TAG=unsloth-creative:candidate bash scripts/build.sh
GPU=1 IMAGE_TAG=unsloth-creative:candidate bash scripts/smoke-test.sh
```

The candidate publication workflow reruns the Docker build and CPU startup smoke test before pushing the versioned GHCR tag. It must not publish `latest`. Actual GPU generation, model switching and memory measurements remain acceptance tests before a stable tag.
