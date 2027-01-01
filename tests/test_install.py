"""Automated tests for nomos templates, presets, and installer."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import install  # noqa: E402

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
ZH_BANNED_PATTERNS = [
    re.compile(r"不是[^。！？\n]{1,30}而是"),
    re.compile(r"不再是[^。！？\n]{1,30}而是"),
    re.compile(r"并非[^。！？\n]{1,30}而是"),
    re.compile(r"不只是[^。！？\n]{1,30}更是"),
]


class InstallerTests(unittest.TestCase):
    def test_list_presets_returns_expected_four(self) -> None:
        presets = install.available_presets()
        self.assertEqual(
            presets,
            ["code-review", "frontend-visual", "lean-builder", "office-docs"],
        )

    def test_en_and_zh_generation_for_all_targets(self) -> None:
        expected_targets = {
            "agents": "AGENTS.md",
            "claude": "CLAUDE.md",
            "gemini": "GEMINI.md",
            "cursor-mdc": ".cursor/rules/nomos.mdc",
            "cursor": ".cursorrules",
        }
        with tempfile.TemporaryDirectory() as tmp:
            for lang, marker in [("en", "AGENT OPERATING PROTOCOL"), ("zh", "AGENT 运行协议")]:
                for target_key, filename in expected_targets.items():
                    dest = Path(tmp) / f"{lang}-{target_key}"
                    rc = install.main(
                        ["--lang", lang, "--target", target_key, "--dest", str(dest)]
                    )
                    self.assertEqual(rc, 0)
                    out_file = dest / filename
                    self.assertTrue(out_file.is_file())
                    text = out_file.read_text(encoding="utf-8")
                    self.assertIn(marker, text)
                    self.assertIn("R1", text)
                    self.assertIn("## 8.", text)
                    self.assertTrue(text.endswith("\n"))
                    if target_key == "cursor-mdc":
                        self.assertTrue(text.startswith("---\ndescription: "))
                        self.assertIn("\nalwaysApply: true\n---\n\n", text)

    def test_target_all_installs_four_client_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            rc = install.main(["--lang", "en", "--target", "all", "--dest", str(dest)])
            self.assertEqual(rc, 0)
            for rel in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursor/rules/nomos.mdc"):
                self.assertTrue((dest / rel).is_file(), f"Missing {rel}")
            self.assertFalse((dest / ".cursorrules").exists())
            mdc = (dest / ".cursor/rules/nomos.mdc").read_text(encoding="utf-8")
            self.assertIn("alwaysApply: true", mdc)

    def test_target_all_refuses_partial_overwrite_without_backup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            existing = dest / "CLAUDE.md"
            existing.write_text("custom claude rules\n", encoding="utf-8")
            rc = install.main(["--lang", "en", "--target", "all", "--dest", str(dest)])
            self.assertEqual(rc, 1)
            self.assertEqual(existing.read_text(encoding="utf-8"), "custom claude rules\n")
            self.assertFalse((dest / "AGENTS.md").exists())
            self.assertFalse((dest / "GEMINI.md").exists())
            self.assertFalse((dest / ".cursor/rules/nomos.mdc").exists())

    def test_preset_combination_and_deduplication(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            rc = install.main(
                [
                    "--lang",
                    "zh",
                    "--target",
                    "claude",
                    "--preset",
                    "lean-builder, office-docs",
                    "--preset",
                    "lean-builder,code-review",
                    "--dest",
                    str(dest),
                ]
            )
            self.assertEqual(rc, 0)
            text = (dest / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertIn("## 已启用的场景模块", text)
            self.assertEqual(text.count("# Preset: Lean Builder"), 1)
            self.assertEqual(text.count("# Preset: Office Docs"), 1)
            self.assertEqual(text.count("# Preset: Cold-Start Adversarial Code Review"), 1)

    def test_unknown_and_traversal_preset_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rc_unknown = install.main(["--preset", "nonexistent", "--dest", tmp])
            self.assertEqual(rc_unknown, 2)
            rc_traversal = install.main(["--preset", "../AGENTS", "--dest", tmp])
            self.assertEqual(rc_traversal, 2)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_dry_run_creates_nothing_and_leaves_existing_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            rc_new = install.main(
                ["--lang", "en", "--target", "agents", "--preset", "lean-builder", "--dry-run", "--dest", str(dest)]
            )
            self.assertEqual(rc_new, 0)
            self.assertFalse((dest / "AGENTS.md").exists())

            existing = dest / "AGENTS.md"
            original = "custom user rules\n"
            existing.write_text(original, encoding="utf-8")

            rc_exists = install.main(
                ["--lang", "en", "--target", "agents", "--dry-run", "--backup", "--dest", str(dest)]
            )
            self.assertEqual(rc_exists, 0)
            self.assertEqual(existing.read_text(encoding="utf-8"), original)
            self.assertFalse((dest / "AGENTS.md.bak").exists())

    def test_overwrite_protection_and_non_destructive_backups(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            target = dest / "AGENTS.md"
            first_content = "original v1\n"
            target.write_text(first_content, encoding="utf-8")

            rc_refused = install.main(["--lang", "en", "--target", "agents", "--dest", str(dest)])
            self.assertEqual(rc_refused, 1)
            self.assertEqual(target.read_text(encoding="utf-8"), first_content)
            self.assertFalse((dest / "AGENTS.md.bak").exists())

            rc_bak1 = install.main(["--lang", "en", "--target", "agents", "--backup", "--dest", str(dest)])
            self.assertEqual(rc_bak1, 0)
            self.assertEqual((dest / "AGENTS.md.bak").read_text(encoding="utf-8"), first_content)
            en_text = target.read_text(encoding="utf-8")
            self.assertIn("AGENT OPERATING PROTOCOL", en_text)
            self.assertIn("R1", en_text)
            self.assertIn("## 8.", en_text)

            second_content = "edited v2\n"
            target.write_text(second_content, encoding="utf-8")
            rc_bak2 = install.main(["--lang", "zh", "--target", "agents", "--backup", "--dest", str(dest)])
            self.assertEqual(rc_bak2, 0)
            self.assertEqual((dest / "AGENTS.md.bak").read_text(encoding="utf-8"), first_content)
            self.assertEqual((dest / "AGENTS.md.bak.1").read_text(encoding="utf-8"), second_content)
            zh_text = target.read_text(encoding="utf-8")
            self.assertIn("AGENT 运行协议", zh_text)
            self.assertIn("R1", zh_text)
            self.assertIn("## 8.", zh_text)

    def test_dangling_symlink_target_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            missing = dest / "does-not-exist.md"
            target = dest / "AGENTS.md"
            target.symlink_to(missing)

            rc_default = install.main(["--lang", "en", "--target", "agents", "--dest", str(dest)])
            self.assertEqual(rc_default, 1)
            self.assertTrue(target.is_symlink())
            self.assertFalse(missing.exists())

            rc_backup = install.main(["--lang", "en", "--target", "agents", "--backup", "--dest", str(dest)])
            self.assertEqual(rc_backup, 1)
            self.assertTrue(target.is_symlink())
            self.assertFalse(missing.exists())
            self.assertFalse((dest / "AGENTS.md.bak").exists())

            dangling_bak = dest / "AGENTS.md.bak"
            dangling_bak.symlink_to(dest / "missing-bak-target")
            self.assertEqual(install.next_backup_path(target).name, "AGENTS.md.bak.1")

    def test_directory_target_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            target = dest / "AGENTS.md"
            target.mkdir()

            rc_default = install.main(["--lang", "en", "--target", "agents", "--dest", str(dest)])
            self.assertEqual(rc_default, 1)
            self.assertTrue(target.is_dir())

            rc_backup = install.main(["--lang", "en", "--target", "agents", "--backup", "--dest", str(dest)])
            self.assertEqual(rc_backup, 1)
            self.assertTrue(target.is_dir())
            self.assertFalse((dest / "AGENTS.md.bak").exists())

    @unittest.skipIf(sys.platform == "win32", "POSIX sh wrapper requires Unix shell and python3")
    def test_shell_wrapper_executes_locally(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [
                    "sh",
                    str(REPO_ROOT / "scripts" / "install.sh"),
                    "--lang",
                    "en",
                    "--target",
                    "agents",
                    "--preset",
                    "code-review",
                    "--dest",
                    tmp,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            out = (Path(tmp) / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("AGENT OPERATING PROTOCOL", out)
            self.assertIn("R1", out)
            self.assertIn("## 8.", out)
            self.assertIn("Cold-Start Adversarial Code Review", out)


class RepositoryIntegrityTests(unittest.TestCase):
    def test_master_templates_within_size_bounds_and_synced(self) -> None:
        for rel in ["AGENTS.md", "templates/AGENTS.en.md", "templates/AGENTS.zh-CN.md"]:
            size = (REPO_ROOT / rel).stat().st_size
            self.assertGreaterEqual(size, 4_096, f"{rel} too small ({size} bytes)")
            self.assertLessEqual(size, 10_240, f"{rel} exceeds 10 KB limit ({size} bytes)")

        root_bytes = (REPO_ROOT / "AGENTS.md").read_bytes()
        en_bytes = (REPO_ROOT / "templates" / "AGENTS.en.md").read_bytes()
        self.assertEqual(root_bytes, en_bytes, "AGENTS.md must stay byte-identical to templates/AGENTS.en.md")

        all_presets = install.available_presets()
        combined_en = install.render_bundle("en", all_presets).encode("utf-8")
        combined_zh = install.render_bundle("zh", all_presets).encode("utf-8")
        self.assertLessEqual(len(combined_en), 24_000, "EN bundle + all presets exceeds 24 KB")
        self.assertLessEqual(len(combined_zh), 24_000, "ZH bundle + all presets exceeds 24 KB")

    def test_relative_markdown_links_resolve(self) -> None:
        md_files = list(REPO_ROOT.rglob("*.md"))
        self.assertGreaterEqual(len(md_files), 9)
        for md_file in md_files:
            content = md_file.read_text(encoding="utf-8")
            for raw_target in LINK_RE.findall(content):
                target = raw_target.strip()
                if (
                    target.startswith("http://")
                    or target.startswith("https://")
                    or target.startswith("mailto:")
                    or target.startswith("#")
                ):
                    continue
                rel_part = target.split("#", 1)[0].strip()
                if not rel_part:
                    continue
                resolved = (md_file.parent / rel_part).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken link {target!r} in {md_file.relative_to(REPO_ROOT)}",
                )

    def test_skill_frontmatter_present(self) -> None:
        skill_text = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_text.startswith("---\n"))
        parts = skill_text.split("---\n", 2)
        self.assertEqual(len(parts), 3)
        frontmatter = parts[1]
        self.assertIn("name: nomos", frontmatter)
        self.assertIn("description:", frontmatter)

    def test_chinese_docs_free_of_ai_negation_cliches(self) -> None:
        for rel in ["README.zh-CN.md", "templates/AGENTS.zh-CN.md"]:
            lines = (REPO_ROOT / rel).read_text(encoding="utf-8").splitlines()
            for lineno, line in enumerate(lines, start=1):
                checked = re.sub(r"「[^」]*」", "", line) if "禁用" in line else line
                for pattern in ZH_BANNED_PATTERNS:
                    self.assertIsNone(
                        pattern.search(checked),
                        f"Found AI negation cliché matching {pattern.pattern!r} in {rel}:{lineno}",
                    )

    def test_compliance_files_and_ci_present(self) -> None:
        self.assertIn("Copyright (c) 2026-2027 SuperEric", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("supereric918@gmail.com", (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8"))
        self.assertTrue((REPO_ROOT / "CONTRIBUTING.md").is_file())
        ci_text = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("unittest discover -s tests -v", ci_text)


if __name__ == "__main__":
    unittest.main()
