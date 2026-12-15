#!/usr/bin/env python3
"""Headless Chromium JS-rendered ISO 28500 WARC/1.1 archiver (`warc-browser`).

Navigates a site with Playwright up to `--depth` (0..3) and `--max-pages` (1..50),
writes every intercepted HTTP response as a multi-member gzipped WARC/1.1 record
into `<out_dir>/<slug>_<ts>.warc.gz` plus an accompanying `.cdx` index, and emits
a verifiable CSV manifest (with SHA-256) to stdout.
"""

from __future__ import annotations

import argparse
import collections
import datetime
import gzip
import hashlib
import re
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urldefrag, urljoin, urlparse

from toolkit_utils import fail, get_targets, now_iso, print_csv


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", value.strip().lower()).strip("_.")
    return slug[:80] or "site"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _warc_date(dt: datetime.datetime | None = None) -> str:
    dt = dt or datetime.datetime.now(datetime.timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _write_gzip_warc_record(fp, headers: list[tuple[str, str]], payload: bytes) -> tuple[int, int]:
    """Write a single ISO 28500 WARC/1.1 record as an independent gzip member.

    Returns `(offset, compressed_length)` for CDX indexing.
    """
    offset = fp.tell()
    header_lines = ["WARC/1.1"]
    for k, v in headers:
        header_lines.append(f"{k}: {v}")
    header_lines.append(f"Content-Length: {len(payload)}")
    raw_record = ("\r\n".join(header_lines) + "\r\n\r\n").encode("utf-8") + payload + b"\r\n\r\n"
    compressed = gzip.compress(raw_record, mtime=0)
    fp.write(compressed)
    return offset, len(compressed)


def write_warc_archive(
    warc_path: Path,
    cdx_path: Path,
    captured_responses: list[dict[str, Any]],
) -> tuple[str, int]:
    """Write warcinfo + response records to `warc_path` and CDX index to `cdx_path`."""
    warc_path.parent.mkdir(parents=True, exist_ok=True)
    cdx_lines = [" CDX N b a m s k r M S V g"]

    with warc_path.open("wb") as wfp:
        info_payload = (
            "software: bolivia-web-recon/warc-browser 0.4\r\n"
            "format: WARC File Format 1.1\r\n"
            "conformsTo: https://iipc.github.io/warc-specifications/specifications/warc-format/warc-1.1/\r\n"
        ).encode("utf-8")
        _write_gzip_warc_record(
            wfp,
            [
                ("WARC-Type", "warcinfo"),
                ("WARC-Date", _warc_date()),
                ("WARC-Filename", warc_path.name),
                ("WARC-Record-ID", f"<urn:uuid:{uuid.uuid4()}>"),
                ("Content-Type", "application/warc-fields"),
            ],
            info_payload,
        )

        for item in captured_responses:
            url = str(item["url"])
            status = int(item.get("status", 200))
            resp_headers = item.get("headers") or {}
            body: bytes = item.get("body") or b""

            http_lines = [f"HTTP/1.1 {status} OK"]
            for hk, hv in resp_headers.items():
                if hk.lower() in ("content-encoding", "transfer-encoding"):
                    continue
                http_lines.append(f"{hk}: {hv}")
            http_lines.append(f"Content-Length: {len(body)}")
            http_payload = ("\r\n".join(http_lines) + "\r\n\r\n").encode("utf-8", errors="replace") + body

            payload_sha256 = hashlib.sha256(body).hexdigest()
            warc_dt = item.get("timestamp") or datetime.datetime.now(datetime.timezone.utc)
            offset, comp_len = _write_gzip_warc_record(
                wfp,
                [
                    ("WARC-Type", "response"),
                    ("WARC-Target-URI", url),
                    ("WARC-Date", _warc_date(warc_dt)),
                    ("WARC-Record-ID", f"<urn:uuid:{uuid.uuid4()}>"),
                    ("WARC-Payload-Digest", f"sha256:{payload_sha256}"),
                    ("Content-Type", "application/http; msgtype=response"),
                ],
                http_payload,
            )

            mime = str(resp_headers.get("content-type", "application/octet-stream")).split(";")[0].strip() or "-"
            ts_compact = warc_dt.strftime("%Y%m%d%H%M%S")
            cdx_lines.append(
                f"{url} {ts_compact} {url} {mime} {status} sha256:{payload_sha256} - - {comp_len} {offset} {warc_path.name}"
            )

    cdx_path.write_text("\n".join(cdx_lines) + "\n", encoding="utf-8")
    return _sha256_file(warc_path), warc_path.stat().st_size


def crawl_browser_to_warc(
    target: str,
    *,
    depth: int = 1,
    max_pages: int = 10,
    out_dir: Path,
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

    start_url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"
    base_host = (urlparse(start_url).hostname or "").lower()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir.mkdir(parents=True, exist_ok=True)
    warc_path = out_dir / f"{_slugify(base_host)}_{stamp}_browser.warc.gz"
    cdx_path = out_dir / f"{_slugify(base_host)}_{stamp}_browser.cdx"

    captured_responses: list[dict[str, Any]] = []
    visited: set[str] = set()
    queue: collections.deque[tuple[str, int]] = collections.deque([(start_url, 0)])
    pages_captured = 0

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(
                ignore_https_errors=True,
                user_agent="bolivia-web-recon/0.4 (+https://github.com/andres-chirinos/crtsh_scanner)",
            )
            page = context.new_page()

            def _on_response(resp):
                try:
                    body = resp.body()
                except Exception:
                    body = b""
                captured_responses.append(
                    {
                        "url": resp.url,
                        "status": resp.status,
                        "headers": dict(resp.headers),
                        "body": body,
                        "timestamp": datetime.datetime.now(datetime.timezone.utc),
                    }
                )

            page.on("response", _on_response)

            while queue and pages_captured < max_pages:
                cur_url, cur_depth = queue.popleft()
                norm_url, _ = urldefrag(cur_url)
                if norm_url in visited:
                    continue
                visited.add(norm_url)

                try:
                    page.goto(norm_url, wait_until="networkidle", timeout=timeout_ms)
                    pages_captured += 1
                except Exception:
                    continue

                if cur_depth < depth:
                    try:
                        hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.getAttribute('href'))")
                    except Exception:
                        hrefs = []
                    for href in hrefs:
                        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                            continue
                        nxt, _ = urldefrag(urljoin(page.url, href))
                        parsed = urlparse(nxt)
                        if parsed.scheme in ("http", "https") and (parsed.hostname or "").lower() == base_host:
                            if nxt not in visited:
                                queue.append((nxt, cur_depth + 1))

            browser.close()
    except Exception as exc:
        return {"ok": False, "status": "", "error": str(exc)[:300]}

    if not captured_responses:
        return {"ok": False, "status": "1", "error": "No se capturaron respuestas HTTP durante el crawl"}

    warc_sha256, warc_bytes = write_warc_archive(warc_path, cdx_path, captured_responses)
    return {
        "ok": True,
        "status": "0",
        "error": "",
        "wb_depth": depth,
        "wb_max_pages": max_pages,
        "wb_warc_path": str(warc_path),
        "wb_cdx_path": str(cdx_path),
        "wb_warc_sha256": warc_sha256,
        "wb_warc_bytes": warc_bytes,
        "wb_pages_captured": pages_captured,
        "wb_resources_captured": len(captured_responses),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="JS-rendered Playwright WARC/1.1 archiver (CSV manifest stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to crawl and archive")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--depth", type=int, default=1, help="Link crawl depth (0-3, default: 1)")
    parser.add_argument("--max-pages", type=int, default=10, help="Max HTML pages per site (1-50, default: 10)")
    parser.add_argument("--out-dir", default="data/warc-browser", help="Output directory for .warc.gz and .cdx")
    parser.add_argument("--timeout", type=int, default=25, help="Per-page timeout in seconds (default: 25)")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")
    if args.depth < 0 or args.depth > 3:
        fail("depth debe estar entre 0 y 3")
    if args.max_pages < 1 or args.max_pages > 50:
        fail("max-pages debe estar entre 1 y 50")

    results = []
    for t in targets:
        out = crawl_browser_to_warc(
            t,
            depth=args.depth,
            max_pages=args.max_pages,
            out_dir=Path(args.out_dir),
            timeout_ms=max(1000, args.timeout * 1000),
        )
        payload = {
            "timestamp": now_iso(),
            "action": "warc_browser",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
            "wb_depth": out.get("wb_depth", args.depth),
            "wb_max_pages": out.get("wb_max_pages", args.max_pages),
            "wb_warc_path": out.get("wb_warc_path", ""),
            "wb_cdx_path": out.get("wb_cdx_path", ""),
            "wb_warc_sha256": out.get("wb_warc_sha256", ""),
            "wb_warc_bytes": out.get("wb_warc_bytes", 0),
            "wb_pages_captured": out.get("wb_pages_captured", 0),
            "wb_resources_captured": out.get("wb_resources_captured", 0),
        }
        results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
