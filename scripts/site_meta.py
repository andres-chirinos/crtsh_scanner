#!/usr/bin/env python3
"""Lightweight web metadata, security header, standard files, and hyperlink graph extractor."""

from __future__ import annotations

import argparse
from typing import Any
from urllib.parse import urljoin, urlparse

import requests
import urllib3
from bs4 import BeautifulSoup

from toolkit_utils import fail, get_targets, now_iso, print_csv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

USER_AGENT = "bolivia-web-recon/0.4 (+https://github.com/andres-chirinos/crtsh_scanner)"


def _probe_well_known(session: requests.Session, base_origin: str, path: str, timeout: float) -> bool:
    url = urljoin(base_origin, path)
    try:
        resp = session.get(url, timeout=min(timeout, 6.0), allow_redirects=True, verify=False)
        return resp.status_code == 200 and bool(resp.text.strip())
    except requests.RequestException:
        return False


def _fetch_page(session: requests.Session, target: str, timeout: float) -> requests.Response:
    if target.startswith(("http://", "https://")):
        return session.get(target, timeout=timeout, allow_redirects=True, verify=False)
    try:
        return session.get(f"https://{target}", timeout=timeout, allow_redirects=True, verify=False)
    except requests.RequestException:
        return session.get(f"http://{target}", timeout=timeout, allow_redirects=True, verify=False)


def inspect_site_meta(target: str, timeout: float = 12.0, check_well_known: bool = True) -> dict[str, Any]:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})

    try:
        resp = _fetch_page(session, target.strip(), timeout=timeout)
    except requests.RequestException as exc:
        return {"ok": False, "status": "", "error": str(exc)}

    headers = resp.headers
    final_url = resp.url
    parsed_final = urlparse(final_url)
    origin = f"{parsed_final.scheme}://{parsed_final.netloc}/"
    base_host = (parsed_final.hostname or "").lower()

    title = ""
    description = ""
    html_lang = ""
    internal_links = 0
    external_links = 0
    external_domains: set[str] = set()
    rss_feeds: list[str] = []

    content_type = headers.get("Content-Type", "")
    if "html" in content_type.lower() or "<html" in resp.text[:1024].lower():
        soup = BeautifulSoup(resp.text[:512_000], "html.parser")
        if soup.html and soup.html.get("lang"):
            html_lang = str(soup.html.get("lang")).strip()[:32]
        if soup.title and soup.title.string:
            title = " ".join(soup.title.string.split())[:200]
        meta_desc = soup.find("meta", attrs={"name": lambda v: v and v.lower() == "description"})
        if meta_desc and meta_desc.get("content"):
            description = " ".join(str(meta_desc.get("content")).split())[:300]

        for a in soup.find_all("a", href=True):
            href = str(a["href"]).strip()
            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            resolved = urlparse(urljoin(final_url, href))
            link_host = (resolved.hostname or "").lower()
            if not link_host:
                continue
            if link_host == base_host or link_host.endswith(f".{base_host}"):
                internal_links += 1
            else:
                external_links += 1
                external_domains.add(link_host)

        for link in soup.find_all("link", rel=True, href=True):
            ltype = str(link.get("type", "")).lower()
            if "rss" in ltype or "atom" in ltype:
                rss_feeds.append(urljoin(final_url, str(link["href"])))

    has_robots = _probe_well_known(session, origin, "/robots.txt", timeout) if check_well_known else False
    has_sitemap = _probe_well_known(session, origin, "/sitemap.xml", timeout) if check_well_known else False
    has_security = (
        _probe_well_known(session, origin, "/.well-known/security.txt", timeout) if check_well_known else False
    )

    return {
        "ok": True,
        "status": resp.status_code,
        "error": "",
        "meta_final_url": final_url,
        "meta_http_status": resp.status_code,
        "meta_content_type": content_type.split(";")[0].strip(),
        "meta_server": headers.get("Server", ""),
        "meta_powered_by": headers.get("X-Powered-By", ""),
        "meta_title": title,
        "meta_description": description,
        "meta_html_lang": html_lang,
        "meta_has_hsts": "strict-transport-security" in {k.lower() for k in headers},
        "meta_has_csp": "content-security-policy" in {k.lower() for k in headers},
        "meta_has_xfo": "x-frame-options" in {k.lower() for k in headers},
        "meta_has_xcto": "x-content-type-options" in {k.lower() for k in headers},
        "meta_has_robots_txt": has_robots,
        "meta_has_sitemap_xml": has_sitemap,
        "meta_has_security_txt": has_security,
        "meta_internal_links_count": internal_links,
        "meta_external_links_count": external_links,
        "meta_external_domains": ";".join(sorted(external_domains)[:100]),
        "meta_rss_feeds": ";".join(rss_feeds[:10]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Web metadata, security headers, and link graph probe (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="URL(s) or domain(s) to inspect")
    parser.add_argument("--file", help="File with list of targets")
    parser.add_argument("--timeout", type=float, default=12.0, help="HTTP timeout in seconds")
    parser.add_argument("--skip-well-known", action="store_true", help="Skip robots.txt/sitemap.xml/security.txt probes")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    for t in targets:
        out = inspect_site_meta(t, timeout=args.timeout, check_well_known=not args.skip_well_known)
        payload = {
            "timestamp": now_iso(),
            "action": "site_meta",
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
