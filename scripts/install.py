#!/usr/bin/env python3
"""Zero-dependency installer for nomos.

Generates AGENTS.md, CLAUDE.md, GEMINI.md, .cursor/rules/nomos.mdc,
or legacy .cursorrules from canonical templates plus optional scenario presets.
Refuses to silently overwrite existing files.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
PRESETS_DIR = REPO_ROOT / "presets"

TARGET_FILES = {
    "agents": "AGENTS.md",
    "claude": "CLAUDE.md",
    "gemini": "GEMINI.md",
    "cursor-mdc": ".cursor/rules/nomos.mdc",
    "cursor": ".cursorrules",
}
ALL_TARGETS = ("agents", "claude", "gemini", "cursor-mdc")

TEMPLATE_FILES = {
    "en": "AGENTS.en.md",
    "zh": "AGENTS.zh-CN.md",
}

CURSOR_MDC_DESC = {
    "en": "First-principles engineering rules: lean changes, candid trade-offs, real-state verification, and physical safety.",
    "zh": "第一性原则工程纪律：最简改动、客观预警、实证交付与物理安全底线。",
}

SOFT_LIMIT_BYTES = 16_384
HARD_LIMIT_BYTES = 24_000


def available_presets(presets_dir: Path = PRESETS_DIR) -> list[str]:
    if not presets_dir.is_dir():
        return []
    return sorted(p.stem for p in presets_dir.glob("*.md") if p.is_file())


def parse_presets(raw_values: list[str] | None, valid: list[str]) -> list[str]:
    if not raw_values:
        return []
    chosen: list[str] = []
    valid_set = set(valid)
    for raw in raw_values:
        for item in raw.split(","):
            name = item.strip()
            if not name:
                continue
            if "/" in name or "\\" in name or ".." in name:
                raise ValueError(f"Invalid preset name: {name!r}")
            if name not in valid_set:
                options = ", ".join(valid) if valid else "(none found)"
                raise ValueError(f"Unknown preset {name!r}. Available: {options}")
            if name not in chosen:
                chosen.append(name)
    return chosen


def resolve_targets(target: str) -> list[str]:
    return list(ALL_TARGETS) if target == "all" else [target]


def render_bundle(
    lang: str,
    presets: list[str],
    templates_dir: Path = TEMPLATES_DIR,
    presets_dir: Path = PRESETS_DIR,
) -> str:
    template_path = templates_dir / TEMPLATE_FILES[lang]
    if not template_path.is_file():
        raise FileNotFoundError(f"Template not found: {template_path}")

    parts = [template_path.read_text(encoding="utf-8").rstrip("\n")]

    if presets:
        header = "## Active Presets" if lang == "en" else "## 已启用的场景模块"
        parts.append("\n---\n\n" + header)
        for name in presets:
            preset_path = presets_dir / f"{name}.md"
            if not preset_path.is_file():
                raise FileNotFoundError(f"Preset not found: {preset_path}")
            parts.append(preset_path.read_text(encoding="utf-8").rstrip("\n"))

    return "\n\n".join(parts) + "\n"


def format_for_target(target_key: str, body: str, lang: str) -> str:
    if target_key != "cursor-mdc":
        return body
    desc = CURSOR_MDC_DESC[lang]
    frontmatter = f"---\ndescription: {desc}\nalwaysApply: true\n---\n\n"
    return frontmatter + body


def next_backup_path(target: Path) -> Path:
    candidate = target.with_name(f"{target.name}.bak")
    if not os.path.lexists(candidate):
        return candidate
    index = 1
    while True:
        candidate = target.with_name(f"{target.name}.bak.{index}")
        if not os.path.lexists(candidate):
            return candidate
        index += 1


def _check_unsafe_path(path: Path) -> str | None:
    if path.is_symlink():
        return (
            f"Refused to write to symlink target: {path}\n"
            "No files were modified. Replace or remove the symlink before running the installer."
        )
    if path.is_dir():
        return (
            f"Refused to write to directory target: {path}\n"
            "No files were modified. Choose a different --dest or rename the directory."
        )
    return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install nomos rules into any repository."
    )
    parser.add_argument(
        "--lang",
        choices=("en", "zh"),
        default="en",
        help="Base template language (default: en).",
    )
    parser.add_argument(
        "--target",
        choices=(*TARGET_FILES.keys(), "all"),
        default="agents",
        help=(
            "Output mapping: agents->AGENTS.md, claude->CLAUDE.md, gemini->GEMINI.md, "
            "cursor-mdc->.cursor/rules/nomos.mdc, cursor->.cursorrules (legacy), "
            "all->agents+claude+gemini+cursor-mdc."
        ),
    )
    parser.add_argument(
        "--preset",
        action="append",
        default=None,
        help="Comma-separated scenario presets (repeatable), e.g. lean-builder,office-docs.",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=Path.cwd(),
        help="Destination repository directory (default: current directory).",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="If a target file already exists, save a .bak copy before writing.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview target paths, sizes, and backup plans without modifying disk.",
    )
    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="List available scenario presets and exit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    valid_presets = available_presets()
    if args.list_presets:
        for name in valid_presets:
            print(name)
        return 0

    try:
        presets = parse_presets(args.preset, valid_presets)
        base_body = render_bundle(args.lang, presets)
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    dest_dir = args.dest.expanduser().resolve()
    if dest_dir.exists() and not dest_dir.is_dir():
        print(f"Error: destination is not a directory: {dest_dir}", file=sys.stderr)
        return 2

    target_keys = resolve_targets(args.target)
    preset_label = ", ".join(presets) if presets else "none"
    file_plans: list[dict[str, Any]] = []

    for key in target_keys:
        target_path = dest_dir / TARGET_FILES[key]
        unsafe = _check_unsafe_path(target_path)
        if unsafe:
            print(unsafe, file=sys.stderr)
            return 1
        content = format_for_target(key, base_body, args.lang)
        payload = content.encode("utf-8")
        byte_count = len(payload)
        line_count = content.count("\n")
        if byte_count > HARD_LIMIT_BYTES:
            print(
                f"Warning: {TARGET_FILES[key]} is {byte_count:,} bytes (>{HARD_LIMIT_BYTES:,}), "
                "which may hit context truncation limits in some tools.",
                file=sys.stderr,
            )
        elif byte_count > SOFT_LIMIT_BYTES:
            print(
                f"Note: {TARGET_FILES[key]} is {byte_count:,} bytes (>{SOFT_LIMIT_BYTES:,}). "
                "Consider trimming unused presets to keep context lean.",
                file=sys.stderr,
            )
        file_plans.append(
            {
                "key": key,
                "path": target_path,
                "payload": payload,
                "bytes": byte_count,
                "lines": line_count,
                "exists": target_path.exists() or target_path.is_symlink(),
            }
        )

    if args.dry_run:
        print("[dry-run] Would install nomos:")
        print(f"  lang   : {args.lang}")
        print(f"  presets: {preset_label}")
        for fp in file_plans:
            if fp["exists"]:
                if args.backup:
                    status = f"exists -> would back up to {next_backup_path(fp['path']).name}"
                else:
                    status = "exists -> blocked (re-run with --backup to preserve original)"
            else:
                status = "new file"
            print(f"  target : {fp['path']} ({fp['bytes']:,} bytes, {fp['lines']} lines) [{status}]")
        return 0

    blocked = [fp["path"] for fp in file_plans if fp["exists"] and not args.backup]
    if blocked:
        listed = "\n".join(f"  - {p}" for p in blocked)
        print(
            f"Refused to overwrite existing file(s):\n{listed}\n"
            "No files were modified.\n"
            "Re-run with --backup to preserve originals as .bak copies, "
            "or add --dry-run to preview.",
            file=sys.stderr,
        )
        return 1

    dest_dir.mkdir(parents=True, exist_ok=True)
    for fp in file_plans:
        path: Path = fp["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        if fp["exists"] and args.backup:
            backup_path = next_backup_path(path)
            shutil.copy2(path, backup_path)
            print(f"Backed up existing file to {backup_path}")
        path.write_bytes(fp["payload"])
        print(
            f"Installed {path} ({fp['bytes']:,} bytes, {fp['lines']} lines, "
            f"lang={args.lang}, presets={preset_label})"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
