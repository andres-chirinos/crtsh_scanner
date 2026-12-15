#!/usr/bin/env python3
"""Read-only Wayback Machine CDX API lookup (historical archive coverage per URL/domain)."""

from __future__ import annotations

import argparse
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from toolkit_utils import fail, get_targets, now_iso, print_csv

CDX_API_URL = "https://web.archive.org/cdx/search/cdx"


def query_wayback_cdx(target: str, match_type: str = "host", limit: int = 500, timeout: float = 20.0) -> dict[str, Any]:
    clean = target.strip()
    if not clean:
        return {"ok": False, "status": "", "error": "Target requerido"}

    params = urlencode(
        {
            "url": clean,
            "matchType": match_type,
            "output": "json",
            "fl": "timestamp,original,statuscode,mimetype",
            "collapse": "timestamp:6",
            "limit": str(limit),
        }
    )
    req = Request(
        url=f"{CDX_API_URL}?{params}",
        headers={"accept": "application/json", "user-agent": "bolivia-web-recon/0.4"},
    )

    try:
        with urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            rows = json.loads(raw)
            status_code = resp.status
    except HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": exc.read().decode("utf-8", errors="replace")[:300]}
    except (URLError, TimeoutError) as exc:
        return {"ok": False, "status": "", "error": str(exc)}
    except json.JSONDecodeError:
        return {"ok": False, "status": 200, "error": "Respuesta CDX no es JSON valido"}

    if not isinstance(rows, list) or len(rows) <= 1:
        return {
            "ok": True,
            "status": status_code,
            "error": "",
            "wb_match_type": match_type,
            "wb_total_snapshots": 0,
            "wb_first_capture": "",
            "wb_last_capture": "",
            "wb_status_200_count": 0,
            "wb_latest_status": "",
            "wb_latest_mimetype": "",
            "wb_latest_archive_url": "",
        }

    records = rows[1:]
    timestamps = [r[0] for r in records if len(r) >= 4]
    ok_200 = sum(1 for r in records if len(r) >= 4 and str(r[2]) == "200")
    latest = records[-1]
    latest_ts = latest[0] if len(latest) >= 1 else ""
    latest_orig = latest[1] if len(latest) >= 2 else ""
    latest_status = latest[2] if len(latest) >= 3 else ""
    latest_mime = latest[3] if len(latest) >= 4 else ""

    return {
        "ok": True,
        "status": status_code,
        "error": "",
        "wb_match_type": match_type,
        "wb_total_snapshots": len(records),
        "wb_first_capture": timestamps[0] if timestamps else "",
        "wb_last_capture": timestamps[-1] if timestamps else "",
        "wb_status_200_count": ok_200,
        "wb_latest_status": latest_status,
        "wb_latest_mimetype": latest_mime,
        "wb_latest_archive_url": f"https://web.archive.org/web/{latest_ts}/{latest_orig}" if latest_ts else "",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Wayback Machine CDX historical snapshot lookup (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to query")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--match-type", choices=("exact", "prefix", "host", "domain"), default="host")
    parser.add_argument("--limit", type=int, default=500, help="Max CDX rows to inspect (default: 500)")
    parser.add_argument("--timeout", type=float, default=20.0, help="HTTP timeout in seconds")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    for t in targets:
        out = query_wayback_cdx(t, match_type=args.match_type, limit=args.limit, timeout=args.timeout)
        payload = {
            "timestamp": now_iso(),
            "action": "wayback_cdx",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
        }
        if out.get("ok"):
            for k, v in out.items():
                if k not in ("ok", "status", "error"):
                    payload[k] = v
        results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
