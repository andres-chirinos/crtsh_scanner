#!/usr/bin/env python3
"""Generate ISO 28500 `.warc.gz` + `.cdx` web archives via GNU wget with configurable
crawl depth and byte quota, emitting a verifiable CSV manifest (with SHA-256) to stdout.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import re
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from toolkit_utils import ensure_command, fail, get_targets, now_iso, print_csv, run_command


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "_", value.strip().lower()).strip("_.")
    return slug[:80] or "site"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _count_cdx_records(cdx_path: Path) -> int:
    if not cdx_path.is_file():
        return 0
    count = 0
    for line in cdx_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip() and not line.startswith(" CDX "):
            count += 1
    return count


def crawl_to_warc(
    target: str,
    *,
    depth: int = 1,
    quota_mb: int = 25,
    out_dir: Path,
    ignore_robots: bool = False,
    timeout: int = 180,
) -> dict[str, Any]:
    ensure_command("wget")
    raw = target.strip()
    if not raw:
        return {"ok": False, "status": "1", "error": "Target requerido"}

    url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"
    host = urlparse(url).hostname or raw
    out_dir.mkdir(parents=True, exist_ok=True)

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    prefix = out_dir / f"{_slugify(host)}_{stamp}"
    warc_gz = Path(f"{prefix}.warc.gz")
    cdx_file = Path(f"{prefix}.cdx")

    with tempfile.TemporaryDirectory(prefix="wget-mirror-") as tmp_mirror:
        cmd = [
            "wget",
            "--quiet",
            "--no-check-certificate",
            "--recursive",
            f"--level={depth}",
            "--no-parent",
            "--page-requisites",
            "--span-hosts",
            f"--domains={host}",
            f"--quota={quota_mb}m",
            "--timeout=15",
            "--tries=2",
            "--wait=0.5",
            f"--directory-prefix={tmp_mirror}",
            f"--warc-file={prefix}",
            "--warc-cdx",
            f"-e",
            f"robots={'off' if ignore_robots else 'on'}",
            url,
        ]
        result = run_command(cmd, timeout=timeout)

    # wget returns 0 on full success and 8 on partial HTTP errors (e.g. a 404 sub-asset)
    # while still writing a valid .warc.gz archive.
    warc_exists = warc_gz.is_file() and warc_gz.stat().st_size > 0
    ok = warc_exists and result.get("returncode") in (0, 8)

    return {
        "ok": ok,
        "status": str(result.get("returncode", "")),
        "error": "" if ok else (result.get("stderr") or "No se pudo generar el archivo WARC").strip()[:300],
        "warc_depth": depth,
        "warc_quota_mb": quota_mb,
        "warc_path": str(warc_gz) if warc_exists else "",
        "warc_cdx_path": str(cdx_file) if cdx_file.is_file() else "",
        "warc_sha256": _sha256_file(warc_gz) if warc_exists else "",
        "warc_bytes": warc_gz.stat().st_size if warc_exists else 0,
        "warc_pages_captured": _count_cdx_records(cdx_file),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Crawl site into ISO 28500 .warc.gz via GNU wget (CSV manifest stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to archive")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--depth", type=int, default=1, help="Recursive crawl depth (1-5, default: 1)")
    parser.add_argument("--quota-mb", type=int, default=25, help="Max crawl quota in MiB (1-500, default: 25)")
    parser.add_argument("--out-dir", default="data/warc", help="Output directory for .warc.gz and .cdx files")
    parser.add_argument("--ignore-robots", action="store_true", help="Ignore robots.txt (-e robots=off)")
    parser.add_argument("--timeout", type=int, default=180, help="Subprocess timeout in seconds (default: 180)")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")
    if args.depth < 1 or args.depth > 5:
        fail("depth debe estar entre 1 y 5")
    if args.quota_mb < 1 or args.quota_mb > 500:
        fail("quota-mb debe estar entre 1 y 500")

    results = []
    for t in targets:
        out = crawl_to_warc(
            t,
            depth=args.depth,
            quota_mb=args.quota_mb,
            out_dir=Path(args.out_dir),
            ignore_robots=args.ignore_robots,
            timeout=args.timeout,
        )
        payload = {
            "timestamp": now_iso(),
            "action": "warc_crawl",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
            "warc_depth": out.get("warc_depth", args.depth),
            "warc_quota_mb": out.get("warc_quota_mb", args.quota_mb),
            "warc_path": out.get("warc_path", ""),
            "warc_cdx_path": out.get("warc_cdx_path", ""),
            "warc_sha256": out.get("warc_sha256", ""),
            "warc_bytes": out.get("warc_bytes", 0),
            "warc_pages_captured": out.get("warc_pages_captured", 0),
        }
        results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
