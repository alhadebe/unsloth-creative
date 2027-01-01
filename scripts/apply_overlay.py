#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Apply a small, fail-closed overlay to a clean upstream Studio checkout."""
from pathlib import Path
import argparse

PROJECT = Path(__file__).resolve().parents[1]

UI = "studio/frontend/src/"
ROOT = UI + "app/routes/__root.tsx"
INDEX = UI + "app/routes/index.tsx"
ROUTER = UI + "app/router.tsx"
PALETTE = UI + "components/command-palette.tsx"
TOOLS = UI + "features/create/create-tools.tsx"
MAIN = "studio/backend/main.py"

ALLOWED = '["/", "/login", "/signup", "/change-password", "/images", "/video", "/audio", "/library", "/hub", "/monitor", "/api-monitor", "/usage", "/settings"]'

EDITED = (ROOT, INDEX, ROUTER, PALETTE, TOOLS, MAIN)
ADDED = {
    UI + "components/creative-sidebar.tsx": "creative-sidebar.tsx",
    "studio/backend/creative_policy.py": "creative_policy.py",
}


def replace_once(text, old, new, path):
    count = text.count(old)
    if count != 1:
        raise ValueError(f"{path}: expected one anchor, found {count}: {old[:100]!r}")
    return text.replace(old, new, 1)


def plan(root):
    result = {}
    for path in EDITED:
        body = (root / path).read_text(encoding="utf-8")
        def replace(old, new):
            nonlocal body
            body = replace_once(body, old, new, path)
        if path == ROOT:
            replace('import { AppSidebar } from "@/components/app-sidebar";',
                    'import { CreativeSidebar } from "@/components/creative-sidebar";')
            replace("const appSidebar = <AppSidebar />;", "const appSidebar = <CreativeSidebar />;")
            replace("  beforeLoad: async ({ location, preload }) => {",
                    "  beforeLoad: async ({ location, preload }) => {\n"
                    f"    if (!new Set<string>({ALLOWED}).has(location.pathname.replace(/\\/$/, \"\") || \"/\")) {{\n"
                    '      throw redirect({ to: "/images" });\n    }')
            # Auth redirect remains upstream: its /chat readiness logic is used
            # throughout the app. The root guard redirects it to Images.
            replace('throw redirect({ to: "/chat" });', 'throw redirect({ to: "/images" });')
        elif path == INDEX:
            replace('throw redirect(to === "/chat" ? { to, search: { q } } : { to });',
                    'throw redirect(to === "/chat" ? { to: "/images" } : { to });')
        elif path == ROUTER:
            replace('<Link to="/chat">{t("shell.notFound.backToChat")}</Link>',
                    '<Link to="/images">Go to Images</Link>')
        elif path == PALETTE:
            replace('const SETTINGS_TAB_LABELS: Record<SettingsTab, TranslationKey> = {',
                    'const CREATIVE_SHORTCUTS = new Set<ShortcutId>(["switchToHub", "switchToImages", "switchToVideo", "switchToAudio"]);\n'
                    'const SETTINGS_TAB_LABELS: Record<SettingsTab, TranslationKey> = {')
            # Keep all definitions for types, then filter the actual source list.
            replace('const WORKSPACES: {', 'const ALL_WORKSPACES: {')
            replace('const SETTINGS_TAB_LABELS:', 'const WORKSPACES = ALL_WORKSPACES.filter((entry) => CREATIVE_SHORTCUTS.has(entry.id));\n\nconst SETTINGS_TAB_LABELS:')
        elif path == TOOLS:
            # All three media pages share this toolbar, including audio.
            replace('function ToolButtons({\n  page,\n  tools,', 'function ToolButtons({\n  page,\n  tools: upstreamTools,')
            replace('  apart,\n  rail = false,', '  apart: upstreamApart,\n  rail = false,')
            replace('  const t = useT();\n  const canInstallForTraining',
                    '  const tools = upstreamTools.filter((tool) => tool.id !== "train");\n'
                    '  const apart = upstreamApart?.id === "train" ? undefined : upstreamApart;\n'
                    '  const t = useT();\n  const canInstallForTraining')
        elif path == MAIN:
            replace('app.add_middleware(XApiKeyMiddleware)',
                    'app.add_middleware(XApiKeyMiddleware)\n\n'
                    'from creative_policy import CreativePolicy  # noqa: E402\n'
                    'app.add_middleware(CreativePolicy)')
        result[path] = body
    for path, name in ADDED.items():
        if (root / path).exists():
            raise ValueError(f"{path}: overlay target already exists")
        result[path] = (PROJECT / "overlay" / name).read_text(encoding="utf-8")
    return result


def apply(root, check=False, output=None):
    changes = plan(root)
    if not check:
        for path, body in changes.items():
            dest = (output or root) / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding="utf-8")
    print(f"{'Validated' if check else 'Applied'} {len(changes)} Creative changes to {root}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    apply(args.root, check=args.check, output=args.output)
