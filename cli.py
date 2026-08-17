#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wp-remote-publish — tiny CLI for WordPress remote publishing."""

from __future__ import annotations

import argparse
import json
import re
import secrets
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
PHP_PATH = ROOT / "wordpress" / "remote-publish.php"
SECRET_PATH = ROOT / "secret.txt"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


def ensure_secret() -> str:
    if SECRET_PATH.is_file():
        val = SECRET_PATH.read_text(encoding="utf-8").strip()
        if val and val not in {"__RP_SECRET__", "change-me"}:
            return val
    val = secrets.token_urlsafe(32)
    SECRET_PATH.write_text(val + "\n", encoding="utf-8")
    return val


def sync_php_secret(secret: str) -> None:
    if not PHP_PATH.is_file():
        raise SystemExit(f"missing {PHP_PATH}")
    text = PHP_PATH.read_text(encoding="utf-8")
    pattern = r"define\(\s*'RP_SECRET'\s*,\s*'[^']*'\s*\)\s*;"
    repl = f"define('RP_SECRET', '{secret}');"
    if re.search(pattern, text):
        text = re.sub(pattern, repl, text, count=1)
    elif "__RP_SECRET__" in text:
        text = text.replace("__RP_SECRET__", secret)
    else:
        raise SystemExit("RP_SECRET not found in remote-publish.php")
    PHP_PATH.write_text(text, encoding="utf-8")


def remote_request(url: str, secret: str, payload: dict[str, Any], timeout: int = 30) -> dict[str, Any]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "X-RP-Secret": secret,
            "User-Agent": "wp-remote-publish/0.1",
            "Accept": "application/json",
        },
    )
    ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=ctx),
        NoRedirect(),
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            data = json.loads(raw)
            return data if isinstance(data, dict) else {"ok": False, "error": "non-json response"}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                data.setdefault("ok", False)
                return data
        except json.JSONDecodeError:
            pass
        return {"ok": False, "error": f"HTTP {e.code}"}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def read_article(path: Path) -> tuple[str, str, str]:
    raw = path.read_text(encoding="utf-8")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    stem = path.stem.strip()
    title = stem.replace("-", " ").replace("_", " ")
    title = re.sub(r"\s+", " ", title).strip()
    content = raw.strip()
    m = re.match(r"^#\s*(.+)\n([\s\S]*)$", raw)
    if m:
        title = m.group(1).strip()
        content = m.group(2).strip()
    slug = re.sub(r"[^a-z0-9\-]+", "-", stem.lower())
    slug = re.sub(r"-{2,}", "-", slug).strip("-") or "post"
    return title, content, slug


def cmd_init(_: argparse.Namespace) -> int:
    secret = ensure_secret()
    sync_php_secret(secret)
    print("secret.txt created/updated")
    print("wordpress/remote-publish.php secret synced")
    print("Upload wordpress/remote-publish.php to your WordPress root, then run:")
    print("  python3 cli.py info --url https://example.com/remote-publish.php")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    secret = args.secret or ensure_secret()
    data = remote_request(args.url, secret, {"action": "info"})
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("ok") else 1


def cmd_publish(args: argparse.Namespace) -> int:
    secret = args.secret or ensure_secret()
    path = Path(args.file)
    if not path.is_file():
        print(f"file not found: {path}", file=sys.stderr)
        return 1
    title, content, slug = read_article(path)
    if args.title:
        title = args.title
    payload = {
        "action": "publish",
        "title": title,
        "content": content,
        "slug": slug,
        "category_id": int(args.category_id or 0),
        "status": args.status,
    }
    data = remote_request(args.url, secret, payload, timeout=60)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("ok") and data.get("post_id") else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="wp-remote-publish", description="WordPress remote publish CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="generate secret and sync into PHP endpoint")
    p_init.set_defaults(func=cmd_init)

    p_info = sub.add_parser("info", help="probe site info / categories")
    p_info.add_argument("--url", required=True, help="https://example.com/remote-publish.php")
    p_info.add_argument("--secret", default="", help="override secret.txt")
    p_info.set_defaults(func=cmd_info)

    p_pub = sub.add_parser("publish", help="publish one local .txt/.md file")
    p_pub.add_argument("--url", required=True, help="https://example.com/remote-publish.php")
    p_pub.add_argument("--file", required=True, help="local article path")
    p_pub.add_argument("--category-id", type=int, default=0)
    p_pub.add_argument("--status", default="draft", choices=["publish", "draft", "pending", "private"])
    p_pub.add_argument("--title", default="")
    p_pub.add_argument("--secret", default="")
    p_pub.set_defaults(func=cmd_publish)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
