#!/usr/bin/env python3
"""Ping IndexNow API after GitHub Pages deploy for AgentRules Kit."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

HOST = "trainstanding272.github.io"
KEY = "6a3f9c2e1b8d47a09c5e2f1d8b4a6c9e"
URLS = ["https://trainstanding272.github.io/agent-rules-kit/"]


def main() -> None:
    payload = json.dumps({
        "host": HOST,
        "key": KEY,
        "keyLocation": f"https://{HOST}/agent-rules-kit/{KEY}.txt",
        "urlList": URLS,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/IndexNow",
        data=payload,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"IndexNow status: {resp.status}")
    except urllib.error.HTTPError as exc:
        print(f"IndexNow HTTP {exc.code}")
        sys.exit(0)
    except Exception as exc:
        print(f"IndexNow warning: {exc}")
        sys.exit(0)


if __name__ == "__main__":
    main()
