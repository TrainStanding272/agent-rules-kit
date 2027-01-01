#!/usr/bin/env python3
"""Idempotently publish or update AgentRules Kit on Gumroad via API v2."""

from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.parse
import urllib.request

REPO_ROOT = Path(__file__).resolve().parent.parent
API_BASE = "https://api.gumroad.com/v2"

DESCRIPTION_HTML = (
    "<p><strong>Stop coding agents from drifting or blowing your prompt cache.</strong> "
    "Generate lean (&lt;4 KB) <code>AGENTS.md</code>, <code>CLAUDE.md</code>, "
    "<code>.cursorrules</code>, and <code>llms.txt</code> configs for Python, Node, "
    "React, Go, and Docker in 30 seconds, plus automated CI safety guardrails and a "
    "1-command installer.</p>"
    "<h3>What Is Included</h3>"
    "<ul>"
    "<li><strong>5 Complete Stack Packs (15 files):</strong> Python 3.12, Node.js/TypeScript, "
    "React/Next.js, Go 1.22+, and Docker/Compose.</li>"
    "<li><strong>CI Safety Guardrails:</strong> Ready-to-use GitHub Actions workflow checking "
    "PR diff-size caps (15 files / 400 lines), secret leaks, and banned destructive shell commands.</li>"
    "<li><strong>Local Pre-Commit Guard:</strong> Bash hook that blocks <code>.env</code> files "
    "and common API key patterns before they reach Git history.</li>"
    "<li><strong>1-Command Installer:</strong> Run "
    "<code>./install.sh --stack python --target /path/to/repo --with-ci</code> "
    "(supports <code>--dry-run</code> and <code>--force</code>).</li>"
    "</ul>"
    "<p>Zero tracking, zero dependencies beyond Bash, and safe to use in personal and commercial repositories. "
    "Support and issues: <a href=\"https://github.com/TrainStanding272/agent-rules-kit/issues\">"
    "GitHub Issues</a>.</p>"
)


class GumroadClient:
    def __init__(self, token: str):
        self.token = token

    def request(self, method: str, path: str, params=None) -> dict:
        url = path if path.startswith("http") else f"{API_BASE}{path}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json",
            "User-Agent": "AgentRulesKit-Publisher/1.0",
        }
        data = None
        if method == "GET" and params:
            qs = urllib.parse.urlencode(params, doseq=True)
            url = f"{url}{'&' if '?' in url else '?'}{qs}"
        elif params is not None:
            data = urllib.parse.urlencode(params, doseq=True).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"HTTP {exc.code} on {method} {path}: {body}") from exc

        parsed = json.loads(raw)
        if "success" in parsed and not parsed["success"]:
            raise RuntimeError(f"Gumroad API error on {method} {path}: {raw[:500]}")
        return parsed

    def list_all_products(self) -> list[dict]:
        out: list[dict] = []
        nxt: str | None = "/products"
        while nxt:
            r = self.request("GET", nxt)
            out.extend(r.get("products", []))
            u = r.get("next_page_url")
            nxt = u[3:] if (u and u.startswith("/v2")) else (u or None)
        return out

    def upload_downloadable_file(self, file_path: Path) -> str:
        raw = file_path.read_bytes()
        pre = self.request(
            "POST",
            "/files/presign",
            [("filename", file_path.name), ("file_size", str(len(raw)))],
        )
        parts = pre["parts"]
        assert len(parts) == 1, f"Expected single chunk upload, got {len(parts)}"
        put_req = urllib.request.Request(parts[0]["presigned_url"], data=raw, method="PUT")
        put_req.add_header("Content-Length", str(len(raw)))
        with urllib.request.urlopen(put_req, timeout=180) as s3_resp:
            etag = s3_resp.headers.get("ETag") or s3_resp.headers.get("etag")
        assert etag, "Missing ETag on S3 upload"
        done = self.request(
            "POST",
            "/files/complete",
            [
                ("upload_id", pre["upload_id"]),
                ("key", pre["key"]),
                ("parts[][part_number]", "1"),
                ("parts[][etag]", etag),
            ],
        )
        return done["file_url"]

    def upload_direct_image(self, image_path: Path) -> str:
        raw = image_path.read_bytes()
        ctype = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
        md5_b64 = base64.b64encode(hashlib.md5(raw).digest()).decode("ascii")
        du = self.request(
            "POST",
            "/direct_uploads",
            [
                ("blob[filename]", image_path.name),
                ("blob[byte_size]", str(len(raw))),
                ("blob[checksum]", md5_b64),
                ("blob[content_type]", ctype),
            ],
        )
        hdrs = dict(du["direct_upload"].get("headers") or {})
        hdrs.setdefault("Content-Type", ctype)
        hdrs.setdefault("Content-MD5", md5_b64)
        hdrs["Content-Length"] = str(len(raw))
        put_req = urllib.request.Request(du["direct_upload"]["url"], data=raw, headers=hdrs, method="PUT")
        with urllib.request.urlopen(put_req, timeout=180) as s3_resp:
            assert 200 <= s3_resp.status < 300
        return du["signed_id"]


def main() -> None:
    token = os.environ.get("GUMROAD_ACCESS_TOKEN", "").strip().strip('"').strip("'")
    if token.lower().startswith("bearer "):
        token = token[7:].strip()
    if not token:
        raise RuntimeError("GUMROAD_ACCESS_TOKEN is not set")

    meta = json.loads((REPO_ROOT / "product_meta.json").read_text(encoding="utf-8"))
    for field in ("name", "custom_summary", "custom_receipt_text"):
        val = meta[field]
        if "\u2014" in val or "\u2013" in val:
            raise ValueError(f"Em-dash or en-dash forbidden in {field}")

    dist_dir = REPO_ROOT / "dist"
    zip_path = dist_dir / "agent-rules-kit-starter-pack-v1.0.zip"
    cover_main = dist_dir / "cover_main.jpg"
    cover_preview = dist_dir / "cover_preview.jpg"
    thumb_path = dist_dir / "thumb.jpg"
    for p in (zip_path, cover_main, cover_preview, thumb_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing build artifact: {p}. Run scripts/build_pack.py first.")

    client = GumroadClient(token)
    client.request("GET", "/user")
    existing = client.list_all_products()
    slug = meta["slug"]
    match = next((p for p in existing if p.get("custom_permalink") == slug), None)

    if match:
        pid = match["id"]
        update_params = [
            ("name", meta["name"]),
            ("price", str(meta["price_pence"])),
            ("price_currency_type", meta["currency"]),
            ("custom_summary", meta["custom_summary"]),
            ("description", DESCRIPTION_HTML),
            ("custom_receipt_text", meta["custom_receipt_text"]),
        ]
        for tag in meta["tags"]:
            update_params.append(("tags[]", tag))
        client.request("PUT", f"/products/{pid}", update_params)
        detail = client.request("GET", f"/products/{pid}")["product"]
        if not detail.get("files"):
            file_url = client.upload_downloadable_file(zip_path)
            client.request("PUT", f"/products/{pid}", [("files[][url]", file_url), ("files[][name]", zip_path.name)])
        if len(detail.get("covers", [])) < 2:
            for cp in (cover_main, cover_preview):
                client.request("POST", f"/products/{pid}/covers", [("signed_blob_id", client.upload_direct_image(cp))])
        if not detail.get("thumbnail_url"):
            client.request("POST", f"/products/{pid}/thumbnail", [("signed_blob_id", client.upload_direct_image(thumb_path))])
    else:
        file_url = client.upload_downloadable_file(zip_path)
        create_params = [
            ("draft", "true"),
            ("published", "false"),
            ("native_type", "digital"),
            ("name", meta["name"]),
            ("custom_permalink", slug),
            ("price", str(meta["price_pence"])),
            ("price_currency_type", meta["currency"]),
            ("category", meta["category"]),
            ("custom_summary", meta["custom_summary"]),
            ("description", DESCRIPTION_HTML),
            ("custom_receipt_text", meta["custom_receipt_text"]),
            ("files[][url]", file_url),
            ("files[][name]", zip_path.name),
        ]
        for tag in meta["tags"]:
            create_params.append(("tags[]", tag))
        created = client.request("POST", "/products", create_params)
        pid = created["product"]["id"]
        if created["product"].get("published"):
            client.request("PUT", f"/products/{pid}/disable")
        for cp in (cover_main, cover_preview):
            client.request("POST", f"/products/{pid}/covers", [("signed_blob_id", client.upload_direct_image(cp))])
        client.request("POST", f"/products/{pid}/thumbnail", [("signed_blob_id", client.upload_direct_image(thumb_path))])

    client.request("PUT", f"/products/{pid}/enable")
    final = client.request("GET", f"/products/{pid}")["product"]

    assert final.get("published") is True, "Product failed to publish"
    assert int(final.get("price", -1)) == int(meta["price_pence"]), f"Price mismatch: {final.get('price')}"
    assert final.get("currency") == meta["currency"], f"Currency mismatch: {final.get('currency')}"
    assert len(final.get("files", [])) >= 1, "No downloadable file attached"
    assert len(final.get("covers", [])) >= 2, f"Expected >=2 covers, got {len(final.get('covers', []))}"
    assert bool(final.get("thumbnail_url")), "Missing thumbnail"
    assert "\u2014" not in (final.get("name") or ""), "Em-dash found in live name"
    assert "\u2014" not in (final.get("custom_summary") or ""), "Em-dash found in live summary"

    print(json.dumps({
        "status": "LIVE PASS",
        "id": pid,
        "slug": slug,
        "name": final.get("name"),
        "price_pence": final.get("price"),
        "currency": final.get("currency"),
        "short_url": final.get("short_url"),
        "files": len(final.get("files", [])),
        "covers": len(final.get("covers", [])),
        "has_thumbnail": bool(final.get("thumbnail_url")),
        "tags": final.get("tags", []),
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
