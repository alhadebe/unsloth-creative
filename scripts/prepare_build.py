#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Check the checkout and write provenance for a specific immutable base."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from apply_overlay import EDITED, plan

parser = argparse.ArgumentParser()
parser.add_argument("upstream", type=Path)
parser.add_argument("--base-image", required=True)
parser.add_argument("--commit", required=True)
parser.add_argument("--overlay-commit", required=True)
parser.add_argument("--output", type=Path, default=Path(".generated"))
args = parser.parse_args()
actual = subprocess.check_output(["git", "-C", str(args.upstream), "rev-parse", "HEAD"], text=True).strip()
if actual != args.commit:
    raise SystemExit(f"Upstream checkout mismatch: {actual} != {args.commit}")
if "@sha256:" not in args.base_image:
    raise SystemExit("Resolve base image to an immutable registry digest first")
plan(args.upstream)  # all anchors must match before attempting an expensive build
args.output.mkdir(parents=True, exist_ok=True)
manifest = []
for relative in EDITED:
    content = (args.upstream / relative).read_bytes()
    manifest.append(f"{hashlib.sha256(content).hexdigest()}  {relative}\n")
(args.output / "upstream-files.sha256").write_text("".join(manifest))
(args.output / "build-info.json").write_text(json.dumps({
    "upstream_repository": "https://github.com/unslothai/unsloth",
    "upstream_commit": actual,
    "base_image": args.base_image,
    "overlay_repository": "https://github.com/alhadebe/unsloth-creative",
    "overlay_commit": args.overlay_commit,
    "platform": "linux/amd64",
    "edition": "creative-candidate",
}, indent=2) + "\n")
