"""Deterministic smoke tests for AgentRules Kit."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO_ROOT = Path(__file__).resolve().parent.parent
STACKS = ("python", "node-typescript", "react-nextjs", "go", "docker-compose")
BANNED_TERMS = (
    "antigravity",
    "watch_new",
    "rework",
    "6-hour",
    "audited go",
    "uk finance",
    "ukfinancetemplates",
)


class TestAgentRulesKitSmoke(unittest.TestCase):
    def test_required_static_files_exist(self) -> None:
        required = (
            "site/index.html",
            "site/styles.css",
            "site/app.js",
            "site/sitemap.xml",
            "site/robots.txt",
            "site/llms.txt",
            "site/6a3f9c2e1b8d47a09c5e2f1d8b4a6c9e.txt",
            "scripts/indexnow_ping.py",
            "README.md",
            "PACK_README.md",
            "install.sh",
            "product_meta.json",
            "ci-guardrails/agent-guardrails.yml",
            "ci-guardrails/pre-commit-guard.sh",
        )
        for rel in required:
            p = REPO_ROOT / rel
            self.assertTrue(p.exists(), f"Missing required file: {rel}")
            self.assertGreater(p.stat().st_size, 0, f"Empty required file: {rel}")

    def test_seo_and_discoverability_parity(self) -> None:
        html_text = (REPO_ROOT / "site" / "index.html").read_text(encoding="utf-8")
        for token in (
            'rel="canonical"',
            'name="robots"',
            'property="og:title"',
            'name="twitter:card"',
            '"@type": "SoftwareApplication"',
            '"@type": "FAQPage"',
        ):
            self.assertIn(token, html_text, f"Missing SEO token in site/index.html: {token}")
        robots_txt = (REPO_ROOT / "site" / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("sitemap.xml", robots_txt)

    def test_no_banned_internal_words_or_cross_brand_leaks(self) -> None:
        scan_targets: list[Path] = [
            REPO_ROOT / "README.md",
            REPO_ROOT / "PACK_README.md",
            REPO_ROOT / "product_meta.json",
            REPO_ROOT / "install.sh",
            REPO_ROOT / "scripts" / "publish_gumroad.py",
        ]
        for folder in ("site", "packs", "ci-guardrails"):
            scan_targets.extend(p for p in (REPO_ROOT / folder).rglob("*") if p.is_file())

        for path in scan_targets:
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for term in BANNED_TERMS:
                self.assertNotIn(term, text, f"Found banned term '{term}' in {path.relative_to(REPO_ROOT)}")

    def test_product_meta_locked_spec_and_clean_copy(self) -> None:
        meta = json.loads((REPO_ROOT / "product_meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["slug"], "agents-md-claude-md-llms-txt-starter-pack")
        self.assertEqual(meta["name"], "AGENTS.md, CLAUDE.md & llms.txt Multi-Stack Starter Pack")
        self.assertEqual(meta["price_pence"], 1299)
        self.assertEqual(meta["currency"], "gbp")
        self.assertEqual(len(meta["tags"]), 5)
        for tag in meta["tags"]:
            self.assertLessEqual(len(tag), 19, f"Tag too long: {tag}")
        for field in ("name", "custom_summary", "custom_receipt_text"):
            val = meta[field]
            self.assertNotIn("\u2014", val, f"Em-dash found in {field}")
            self.assertNotIn("\u2013", val, f"En-dash found in {field}")

    def test_build_pack_zip_and_installer(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ark_build_") as tmp:
            out_dir = Path(tmp) / "dist"
            subprocess.check_call(
                [sys.executable, str(REPO_ROOT / "scripts" / "build_pack.py"), "--out", str(out_dir)],
                cwd=REPO_ROOT,
            )
            zip_path = out_dir / "agent-rules-kit-starter-pack-v1.0.zip"
            self.assertTrue(zip_path.exists())
            self.assertTrue((out_dir / "cover_main.jpg").exists())
            self.assertTrue((out_dir / "cover_preview.jpg").exists())
            self.assertTrue((out_dir / "thumb.jpg").exists())

            with zipfile.ZipFile(zip_path, "r") as zf:
                names = set(zf.namelist())
                self.assertIn("README.md", names)
                self.assertIn("install.sh", names)
                self.assertIn("ci-guardrails/agent-guardrails.yml", names)
                self.assertIn("ci-guardrails/pre-commit-guard.sh", names)
                for stack in STACKS:
                    for fn in ("AGENTS.md", "CLAUDE.md", "llms.txt"):
                        self.assertIn(f"packs/{stack}/{fn}", names)

            target_dir = Path(tmp) / "sample_repo"
            subprocess.check_call(
                [
                    "bash",
                    str(REPO_ROOT / "install.sh"),
                    "--stack",
                    "python",
                    "--target",
                    str(target_dir),
                    "--with-ci",
                ],
                cwd=REPO_ROOT,
            )
            for rel in (
                "AGENTS.md",
                "CLAUDE.md",
                "llms.txt",
                ".github/workflows/agent-guardrails.yml",
                "scripts/pre-commit-guard.sh",
            ):
                self.assertTrue((target_dir / rel).exists(), f"Installer missing {rel}")

    def test_generator_js_syntax_and_all_stacks(self) -> None:
        subprocess.check_call(["node", "--check", str(REPO_ROOT / "site" / "app.js")])
        script = (
            "const mod = require('./site/app.js');"
            "const stacks = ['python','node-typescript','react-nextjs','go','docker-compose'];"
            "for (const s of stacks) {"
            "  const out = mod.generateFiles({repoName:'demo', stacks:[s]});"
            "  for (const k of ['AGENTS.md','CLAUDE.md','llms.txt']) {"
            "    if (!out[k] || out[k].length < 80) throw new Error('Short output ' + s + ' ' + k);"
            "  }"
            "}"
            "console.log('OK');"
        )
        res = subprocess.check_output(["node", "-e", script], cwd=REPO_ROOT, text=True).strip()
        self.assertEqual(res, "OK")


if __name__ == "__main__":
    unittest.main()
