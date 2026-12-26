#!/usr/bin/env python3
"""Deterministically build the AgentRules Kit deliverable ZIP and Gumroad images."""

from __future__ import annotations

import argparse
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
STACKS = ("python", "node-typescript", "react-nextjs", "go", "docker-compose")
ZIP_NAME = "agent-rules-kit-starter-pack-v1.0.zip"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationSans-{'Bold' if bold else 'Regular'}.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        f"/usr/share/fonts/truetype/dejavu/DejaVuSansMono{'-Bold' if bold else ''}.ttf",
        f"/usr/share/fonts/truetype/liberation/LiberationMono-{'Bold' if bold else 'Regular'}.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return _font(size, bold=bold)


def build_zip(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / ZIP_NAME

    entries: list[tuple[Path, str]] = [
        (REPO_ROOT / "PACK_README.md", "README.md"),
        (REPO_ROOT / "install.sh", "install.sh"),
        (REPO_ROOT / "ci-guardrails" / "agent-guardrails.yml", "ci-guardrails/agent-guardrails.yml"),
        (REPO_ROOT / "ci-guardrails" / "pre-commit-guard.sh", "ci-guardrails/pre-commit-guard.sh"),
    ]
    for stack in STACKS:
        for fname in ("AGENTS.md", "CLAUDE.md", "llms.txt"):
            entries.append((REPO_ROOT / "packs" / stack / fname, f"packs/{stack}/{fname}"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src, arcname in sorted(entries, key=lambda pair: pair[1]):
            if not src.exists():
                raise FileNotFoundError(f"Missing pack source file: {src}")
            info = zipfile.ZipInfo(arcname, date_time=(2026, 12, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if arcname.endswith(".sh") else 0o644
            info.external_attr = (0o100000 | mode) << 16
            zf.writestr(info, src.read_bytes())
    return zip_path


def build_images(out_dir: Path) -> tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Main cover (1280x720)
    cov = Image.new("RGB", (1280, 720), "#0F172A")
    d = ImageDraw.Draw(cov)
    d.rectangle([(0, 0), (1280, 12)], fill="#10B981")
    d.rounded_rectangle([(56, 56), (1224, 664)], radius=24, fill="#111C32", outline="#1E293B", width=2)
    d.rounded_rectangle([(96, 102), (432, 146)], radius=8, fill="#064E3B", outline="#10B981", width=1)
    d.text((116, 113), "AGENTRULES KIT  |  MULTI-STACK v1.0", fill="#A7F3D0", font=_font(16, True))

    d.text((96, 180), "AGENTS.md, CLAUDE.md", fill="#F8FAFC", font=_font(58, True))
    d.text((96, 250), "& llms.txt Starter Pack", fill="#10B981", font=_font(54, True))
    d.text((96, 330), "Stop AI coding agents from leaking secrets, skipping tests, or shipping bloated PRs.", fill="#94A3B8", font=_font(24, False))

    chips = ["Python", "Node / TS", "React / Next.js", "Go", "Docker Compose"]
    cx = 96
    for ch in chips:
        w = int(len(ch) * 11.5) + 38
        d.rounded_rectangle([(cx, 396), (cx + w, 444)], radius=10, fill="#1E293B", outline="#334155", width=1)
        d.text((cx + 18, 409), ch, fill="#E2E8F0", font=_font(18, True))
        cx += w + 14

    bullets = [
        "5 complete stack packs (15 tailored rule & index files)",
        "GitHub Actions guardrail workflow + pre-commit secret blocker",
        "1-command Bash installer (--stack, --with-ci, --dry-run)",
    ]
    by = 486
    for b in bullets:
        d.text((96, by), f"+  {b}", fill="#CBD5E1", font=_font(22, False))
        by += 38

    d.rounded_rectangle([(1020, 562), (1180, 622)], radius=12, fill="#10B981")
    d.text((1052, 576), "£12.99", fill="#0F172A", font=_font(28, True))
    d.text((96, 610), "One-off download  |  Zero tracking  |  Personal & commercial repo use", fill="#64748B", font=_font(18, False))
    cover_main = out_dir / "cover_main.jpg"
    cov.save(cover_main, "JPEG", quality=92)

    # 2. Preview cover (1280x720)
    prev = Image.new("RGB", (1280, 720), "#0F172A")
    dp = ImageDraw.Draw(prev)
    dp.rectangle([(0, 0), (1280, 12)], fill="#10B981")
    dp.text((76, 56), "What Is Inside the ZIP Pack", fill="#F8FAFC", font=_font(42, True))
    dp.text((76, 112), "Install in 10 seconds with ./install.sh --stack python --target /your/repo --with-ci", fill="#94A3B8", font=_mono(19, False))

    dp.rounded_rectangle([(76, 170), (620, 646)], radius=16, fill="#111C32", outline="#334155", width=2)
    dp.text((106, 198), "PACK FILE TREE", fill="#10B981", font=_mono(18, True))
    tree = [
        "README.md",
        "install.sh",
        "ci-guardrails/",
        "  agent-guardrails.yml",
        "  pre-commit-guard.sh",
        "packs/",
        "  python/         (AGENTS, CLAUDE, llms.txt)",
        "  node-typescript/(AGENTS, CLAUDE, llms.txt)",
        "  react-nextjs/   (AGENTS, CLAUDE, llms.txt)",
        "  go/             (AGENTS, CLAUDE, llms.txt)",
        "  docker-compose/ (AGENTS, CLAUDE, llms.txt)",
    ]
    ty = 248
    for line in tree:
        dp.text((106, ty), line, fill="#E2E8F0", font=_mono(17, False))
        ty += 34

    dp.rounded_rectangle([(658, 170), (1204, 646)], radius=16, fill="#111C32", outline="#334155", width=2)
    dp.text((688, 198), "BUILT-IN SAFETY GUARDRAILS", fill="#10B981", font=_mono(18, True))
    guards = [
        ("No secrets in commits", "Blocks .env, API keys & SSH keys\nin pre-commit + GitHub Actions."),
        ("Test before commit", "Exact lint, type-check & test gates\nfor every supported stack."),
        ("PR diff-size caps", "Warns when PRs exceed 15 files\nor 400 changed lines."),
        ("Command allow/ban lists", "Stops destructive shell commands\nlike force-push or rm -rf."),
    ]
    gy = 250
    for title, desc in guards:
        dp.text((688, gy), title, fill="#F8FAFC", font=_font(22, True))
        dp.text((688, gy + 30), desc, fill="#94A3B8", font=_font(18, False))
        gy += 94

    cover_preview = out_dir / "cover_preview.jpg"
    prev.save(cover_preview, "JPEG", quality=92)

    # 3. Thumbnail (600x600)
    th = Image.new("RGB", (600, 600), "#10B981")
    dt = ImageDraw.Draw(th)
    dt.rounded_rectangle([(22, 22), (578, 578)], radius=24, fill="#0F172A")
    dt.rounded_rectangle([(56, 56), (318, 98)], radius=8, fill="#064E3B")
    dt.text((74, 67), "AGENTRULES KIT", fill="#A7F3D0", font=_font(18, True))
    dt.text((56, 134), "AGENTS.md", fill="#F8FAFC", font=_mono(46, True))
    dt.text((56, 198), "CLAUDE.md", fill="#10B981", font=_mono(46, True))
    dt.text((56, 262), "llms.txt", fill="#E2E8F0", font=_mono(46, True))
    dt.text((56, 350), "5 Stack Packs + CI Guardrails", fill="#94A3B8", font=_font(22, False))
    dt.text((56, 386), "Python | Node | React | Go | Docker", fill="#94A3B8", font=_font(20, False))
    dt.rounded_rectangle([(56, 466), (228, 534)], radius=12, fill="#10B981")
    dt.text((88, 483), "£12.99", fill="#0F172A", font=_font(30, True))
    thumb = out_dir / "thumb.jpg"
    th.save(thumb, "JPEG", quality=92)

    return cover_main, cover_preview, thumb


def main() -> None:
    ap = argparse.ArgumentParser(description="Build AgentRules Kit ZIP pack and listing images")
    ap.add_argument("--out", default=str(REPO_ROOT / "dist"), help="Output directory")
    args = ap.parse_args()
    out_dir = Path(args.out).resolve()
    zip_path = build_zip(out_dir)
    cover_main, cover_preview, thumb = build_images(out_dir)
    print(f"ZIP: {zip_path} ({zip_path.stat().st_size} bytes)")
    print(f"COVER_MAIN: {cover_main}")
    print(f"COVER_PREVIEW: {cover_preview}")
    print(f"THUMB: {thumb}")


if __name__ == "__main__":
    main()
