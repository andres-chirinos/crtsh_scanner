#!/usr/bin/env python3
"""Submit URLs to Internet Archive Wayback Machine Save Page Now (SPN) API.

Optional operator-managed credentials (`IA_ACCESS_KEY`, `IA_SECRET_KEY`) are read
out-of-band from the environment (never declared in ODKN `.access.json`).
"""

from __future__ import annotations

import argparse
import os
from typing import Any
from urllib.parse import urljoin

import requests
from dotenv import load_dotenv

from toolkit_utils import fail, get_targets, now_iso, print_csv

load_dotenv()

SPN_URL = "https://web.archive.org/save/"
USER_AGENT = "bolivia-web-recon/0.4 (+https://github.com/andres-chirinos/crtsh_scanner)"


def save_to_wayback(target: str, capture_outlinks: bool = False, timeout: float = 45.0) -> dict[str, Any]:
    raw = target.strip()
    if not raw:
        return {"ok": False, "status": "", "error": "Target requerido"}
    url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"

    headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    ia_access = os.getenv("IA_ACCESS_KEY", "").strip()
    ia_secret = os.getenv("IA_SECRET_KEY", "").strip()
    if ia_access and ia_secret:
        headers["Authorization"] = f"LOW {ia_access}:{ia_secret}"

    data = {"url": url, "capture_all": "1"}
    if capture_outlinks:
        data["capture_outlinks"] = "1"

    try:
        resp = requests.post(SPN_URL, headers=headers, data=data, timeout=timeout, allow_redirects=True)
    except requests.RequestException as exc:
        return {"ok": False, "status": "", "error": str(exc)}

    content_location = resp.headers.get("Content-Location", "")
    job_id = ""
    snapshot_ts = ""
    archived_url = ""

    if "application/json" in resp.headers.get("Content-Type", "").lower():
        try:
            body = resp.json()
            job_id = str(body.get("job_id", ""))
            snapshot_ts = str(body.get("timestamp", ""))
            if body.get("message") and resp.status_code >= 400:
                return {"ok": False, "status": resp.status_code, "error": str(body.get("message"))}
        except ValueError:
            pass

    if content_location:
        archived_url = urljoin("https://web.archive.org", content_location)
    elif snapshot_ts:
        archived_url = f"https://web.archive.org/web/{snapshot_ts}/{url}"

    ok = 200 <= resp.status_code < 400
    return {
        "ok": ok,
        "status": resp.status_code,
        "error": "" if ok else resp.text[:300],
        "wb_job_id": job_id,
        "wb_archived_url": archived_url,
        "wb_snapshot_timestamp": snapshot_ts,
        "wb_content_location": content_location,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Submit URLs to Wayback Machine Save Page Now (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to archive")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--capture-outlinks", action="store_true", help="Also ask SPN to capture outlinks")
    parser.add_argument("--timeout", type=float, default=45.0, help="HTTP timeout in seconds")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    for t in targets:
        out = save_to_wayback(t, capture_outlinks=args.capture_outlinks, timeout=args.timeout)
        payload = {
            "timestamp": now_iso(),
            "action": "wayback_save",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
            "wb_job_id": out.get("wb_job_id", ""),
            "wb_archived_url": out.get("wb_archived_url", ""),
            "wb_snapshot_timestamp": out.get("wb_snapshot_timestamp", ""),
            "wb_content_location": out.get("wb_content_location", ""),
        }
        results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
