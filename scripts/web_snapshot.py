#!/usr/bin/env python3
"""Headless Chromium web snapshot and third-party dependency auditor via Playwright.

Captures a rendered PNG screenshot, post-JS title, console error count, and the set
of third-party external domains requested during page load, emitting a CSV manifest
(with screenshot SHA-256) to stdout.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from toolkit_utils import fail, get_targets, now_iso, print_csv

try:
    from publicsuffixlist import PublicSuffixList
except ModuleNotFoundError:
    PublicSuffixList = None

_PSL = PublicSuffixList() if PublicSuffixList else None


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", value.strip().lower()).strip("_.")
    return slug[:80] or "site"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _registrable_domain(host: str) -> str:
    clean = host.strip().lower().rstrip(".")
    if not clean:
        return ""
    if _PSL is not None:
        priv = _PSL.privatesuffix(clean)
        if priv:
            return priv
    parts = clean.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else clean


def extract_third_party_domains(page_url: str, request_urls: list[str]) -> list[str]:
    base_reg = _registrable_domain(urlparse(page_url).hostname or "")
    third_party: set[str] = set()
    for req_url in request_urls:
        host = (urlparse(req_url).hostname or "").lower()
        if not host:
            continue
        if _registrable_domain(host) != base_reg:
            third_party.add(host)
    return sorted(third_party)


def capture_web_snapshot(
    target: str,
    *,
    out_dir: Path,
    full_page: bool = False,
    timeout_ms: int = 25000,
) -> dict[str, Any]:
    try:
        from playwright.sync_api import sync_playwright
    except ModuleNotFoundError:
        return {
            "ok": False,
            "status": "",
            "error": "Playwright no instalado. Instala con 'pip install .[browser] && playwright install chromium'.",
        }

    raw = target.strip()
    if not raw:
        return {"ok": False, "status": "", "error": "Target requerido"}
    url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"
    out_dir.mkdir(parents=True, exist_ok=True)

    host = urlparse(url).hostname or raw
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    screenshot_path = out_dir / f"{_slugify(host)}_{stamp}.png"

    request_urls: list[str] = []
    console_errors = 0

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(
                ignore_https_errors=True,
                viewport={"width": 1280, "height": 800},
                user_agent="bolivia-web-recon/0.4 (+https://github.com/andres-chirinos/crtsh_scanner)",
            )
            page = context.new_page()
            page.on("request", lambda req: request_urls.append(req.url))

            def _on_console(msg):
                nonlocal console_errors
                if msg.type == "error":
                    console_errors += 1

            page.on("console", _on_console)

            resp = page.goto(url, wait_until="networkidle", timeout=timeout_ms)
            http_status = resp.status if resp else ""
            final_url = page.url
            rendered_title = " ".join((page.title() or "").split())[:200]
            page.screenshot(path=str(screenshot_path), full_page=full_page)
            browser.close()
    except Exception as exc:
        return {"ok": False, "status": "", "error": str(exc)[:300]}

    third_party = extract_third_party_domains(final_url, request_urls)
    exists = screenshot_path.is_file()
    return {
        "ok": True,
        "status": http_status,
        "error": "",
        "snap_final_url": final_url,
        "snap_http_status": http_status,
        "snap_rendered_title": rendered_title,
        "snap_requests_count": len(request_urls),
        "snap_third_party_count": len(third_party),
        "snap_third_party_domains": ";".join(third_party[:100]),
        "snap_console_errors_count": console_errors,
        "snap_screenshot_path": str(screenshot_path) if exists else "",
        "snap_screenshot_sha256": _sha256_file(screenshot_path) if exists else "",
        "snap_screenshot_bytes": screenshot_path.stat().st_size if exists else 0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Playwright web snapshot & third-party domain audit (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to render")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--out-dir", default="data/snapshots", help="Directory for PNG screenshots")
    parser.add_argument("--full-page", action="store_true", help="Capture full scrollable page screenshot")
    parser.add_argument("--timeout", type=int, default=25, help="Page navigation timeout in seconds (default: 25)")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    for t in targets:
        out = capture_web_snapshot(
            t,
            out_dir=Path(args.out_dir),
            full_page=args.full_page,
            timeout_ms=max(1000, args.timeout * 1000),
        )
        payload = {
            "timestamp": now_iso(),
            "action": "web_snapshot",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
            "snap_final_url": out.get("snap_final_url", ""),
            "snap_http_status": out.get("snap_http_status", ""),
            "snap_rendered_title": out.get("snap_rendered_title", ""),
            "snap_requests_count": out.get("snap_requests_count", 0),
            "snap_third_party_count": out.get("snap_third_party_count", 0),
            "snap_third_party_domains": out.get("snap_third_party_domains", ""),
            "snap_console_errors_count": out.get("snap_console_errors_count", 0),
            "snap_screenshot_path": out.get("snap_screenshot_path", ""),
            "snap_screenshot_sha256": out.get("snap_screenshot_sha256", ""),
            "snap_screenshot_bytes": out.get("snap_screenshot_bytes", 0),
        }
        results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
