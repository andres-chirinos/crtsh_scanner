#!/usr/bin/env python3
"""Wappalyzer-style web technology fingerprinter using local JSON signatures (CSV stdout)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import requests
import urllib3
from bs4 import BeautifulSoup

from toolkit_utils import fail, get_targets, now_iso, print_csv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DEFAULT_SIGNATURES = Path(__file__).resolve().parent / "data" / "tech_signatures.json"
USER_AGENT = "bolivia-web-recon/0.4 (+https://github.com/andres-chirinos/crtsh_scanner)"


def load_signatures(path: Path) -> dict[str, dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def match_technologies(
    *,
    headers: dict[str, str],
    cookies: dict[str, str],
    html: str,
    signatures: dict[str, dict[str, Any]],
) -> list[dict[str, str]]:
    lower_headers = {k.lower(): v for k, v in headers.items()}
    cookie_names = list(cookies.keys())

    soup = BeautifulSoup(html[:512_000], "html.parser")
    meta_tags: dict[str, list[str]] = {}
    for m in soup.find_all("meta"):
        name = (m.get("name") or m.get("property") or "").strip().lower()
        content = (m.get("content") or "").strip()
        if name and content:
            meta_tags.setdefault(name, []).append(content)
    script_srcs = [str(s.get("src", "")) for s in soup.find_all("script", src=True)]

    detected: list[dict[str, str]] = []
    for tech_name, rules in signatures.items():
        evidence: list[str] = []
        version = ""

        # Header rules
        for h_name, pattern in (rules.get("headers") or {}).items():
            val = lower_headers.get(h_name.lower())
            if val is not None:
                m = re.search(pattern, val, re.IGNORECASE)
                if m:
                    evidence.append(f"header:{h_name}")
                    if not version and m.lastindex:
                        version = m.group(1) or ""

        # Cookie rules
        for c_pat in rules.get("cookies") or []:
            if any(re.search(c_pat, cname, re.IGNORECASE) for cname in cookie_names):
                evidence.append(f"cookie:{c_pat}")

        # Meta rules
        for m_name, pattern in (rules.get("meta") or {}).items():
            for val in meta_tags.get(m_name.lower(), []):
                m = re.search(pattern, val, re.IGNORECASE)
                if m:
                    evidence.append(f"meta:{m_name}")
                    if not version and m.lastindex:
                        version = m.group(1) or ""

        # Script src rules
        for s_pat in rules.get("scripts") or []:
            for src in script_srcs:
                m = re.search(s_pat, src, re.IGNORECASE)
                if m:
                    evidence.append("script")
                    if not version and m.lastindex:
                        version = m.group(1) or ""
                    break

        # HTML body rules
        for h_pat in rules.get("html") or []:
            m = re.search(h_pat, html[:512_000], re.IGNORECASE)
            if m:
                evidence.append("html")
                if not version and m.lastindex:
                    version = m.group(1) or ""
                break

        if evidence:
            detected.append(
                {
                    "tech_name": tech_name,
                    "tech_category": str(rules.get("category", "Other")),
                    "tech_version": version,
                    "tech_evidence": ";".join(dict.fromkeys(evidence)),
                }
            )

    detected.sort(key=lambda item: (item["tech_category"], item["tech_name"]))
    return detected


def detect_target(target: str, signatures: dict[str, dict[str, Any]], timeout: float = 12.0) -> dict[str, Any]:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})

    url = target.strip()
    try:
        if url.startswith(("http://", "https://")):
            resp = session.get(url, timeout=timeout, allow_redirects=True, verify=False)
        else:
            try:
                resp = session.get(f"https://{url}", timeout=timeout, allow_redirects=True, verify=False)
            except requests.RequestException:
                resp = session.get(f"http://{url}", timeout=timeout, allow_redirects=True, verify=False)
    except requests.RequestException as exc:
        return {"ok": False, "status": "", "error": str(exc)}

    techs = match_technologies(
        headers=dict(resp.headers),
        cookies=dict(resp.cookies.get_dict()),
        html=resp.text,
        signatures=signatures,
    )
    return {
        "ok": True,
        "status": resp.status_code,
        "error": "",
        "tech_final_url": resp.url,
        "technologies": techs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Wappalyzer-style technology detector (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to fingerprint")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--signatures", default=str(DEFAULT_SIGNATURES), help="Path to signatures JSON")
    parser.add_argument("--timeout", type=float, default=12.0, help="HTTP timeout in seconds")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    signatures = load_signatures(Path(args.signatures))
    results = []

    for t in targets:
        out = detect_target(t, signatures=signatures, timeout=args.timeout)
        base = {
            "timestamp": now_iso(),
            "action": "tech_detect",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", ""),
            "error": out.get("error", ""),
        }
        if out.get("ok"):
            base["tech_final_url"] = out.get("tech_final_url", "")
            techs = out.get("technologies") or []
            if not techs:
                row = base.copy()
                row.update({"tech_name": "", "tech_category": "", "tech_version": "", "tech_evidence": ""})
                results.append(row)
            else:
                for tech in techs:
                    row = base.copy()
                    row.update(tech)
                    results.append(row)
        else:
            results.append(base)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
