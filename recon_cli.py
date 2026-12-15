#!/usr/bin/env python3
"""Unified ODKN cli-sandbox entrypoint (`recon-cli`) for crtsh_scanner utilities.

Accepts typed positional arguments after `--` (matching ODKN-E010 `argv_template[]`
rules) and delegates to the scripts under `scripts/` without breaking their
standalone CLI contracts.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ALLOWED_DNS_TYPES = ("A", "AAAA", "CNAME", "MX", "TXT", "NS", "SOA", "PTR")


def _repo_root() -> Path:
    env_root = os.environ.get("RECON_TOOLKIT_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return Path(__file__).resolve().parent


def _run_script(script_rel: str, script_args: list[str]) -> int:
    root = _repo_root()
    script_path = root / script_rel
    if not script_path.is_file():
        print(f"recon-cli: script not found: {script_path}", file=sys.stderr)
        return 2
    cmd = [sys.executable, str(script_path), *script_args]
    completed = subprocess.run(cmd, check=False)
    return completed.returncode


def _cmd_simple(script_rel: str, args: argparse.Namespace) -> int:
    return _run_script(script_rel, ["--target", args.target])


def _cmd_crtsh(args: argparse.Namespace) -> int:
    script_args = [
        "--target",
        args.target,
        "--source",
        args.source,
        "--query-type",
        args.query_type,
        "--output-format",
        args.output_format,
    ]
    if args.exclude_expired:
        script_args.append("--exclude-expired")
    if args.extended:
        script_args.append("--extended")
    if args.source == "db":
        script_args.extend(["--db-limit", str(args.db_limit)])
    if args.levels is not None:
        script_args.extend(["--levels", str(args.levels)])
    return _run_script("scripts/crtsh.py", script_args)


def _cmd_dns(script_rel: str, args: argparse.Namespace) -> int:
    record_type = (args.record_type_pos or args.record_type or "A").upper()
    if record_type not in ALLOWED_DNS_TYPES:
        print(
            f"recon-cli: invalid record_type {record_type!r}; expected one of {', '.join(ALLOWED_DNS_TYPES)}",
            file=sys.stderr,
        )
        return 2
    return _run_script(script_rel, ["--target", args.target, "--record-type", record_type])


def _cmd_ping(args: argparse.Namespace) -> int:
    if args.count < 1 or args.count > 20:
        print("recon-cli: --count must be between 1 and 20", file=sys.stderr)
        return 2
    return _run_script("scripts/ping.py", ["--target", args.target, "--count", str(args.count)])


def _cmd_traceroute(args: argparse.Namespace) -> int:
    if args.max_hops < 1 or args.max_hops > 64:
        print("recon-cli: --max-hops must be between 1 and 64", file=sys.stderr)
        return 2
    return _run_script(
        "scripts/traceroute.py",
        ["--target", args.target, "--max-hops", str(args.max_hops)],
    )


def _cmd_tls_audit(args: argparse.Namespace) -> int:
    if args.port < 1 or args.port > 65535:
        print("recon-cli: --port must be between 1 and 65535", file=sys.stderr)
        return 2
    return _run_script(
        "scripts/tls_audit.py",
        ["--target", args.target, "--port", str(args.port), "--timeout", str(args.timeout)],
    )


def _cmd_site_meta(args: argparse.Namespace) -> int:
    script_args = ["--target", args.target, "--timeout", str(args.timeout)]
    if args.skip_well_known:
        script_args.append("--skip-well-known")
    return _run_script("scripts/site_meta.py", script_args)


def _cmd_tech_detect(args: argparse.Namespace) -> int:
    return _run_script("scripts/tech_detect.py", ["--target", args.target, "--timeout", str(args.timeout)])


def _cmd_wayback_cdx(args: argparse.Namespace) -> int:
    return _run_script(
        "scripts/wayback_cdx.py",
        [
            "--target",
            args.target,
            "--match-type",
            args.match_type,
            "--limit",
            str(args.limit),
        ],
    )


def _cmd_wayback_save(args: argparse.Namespace) -> int:
    script_args = ["--target", args.target]
    if args.capture_outlinks:
        script_args.append("--capture-outlinks")
    return _run_script("scripts/wayback_save.py", script_args)


def _cmd_warc_crawl(args: argparse.Namespace) -> int:
    depth_raw = args.depth_pos if args.depth_pos is not None else args.depth
    try:
        depth = int(depth_raw)
    except (TypeError, ValueError):
        print(f"recon-cli: invalid depth {depth_raw!r}", file=sys.stderr)
        return 2
    if depth < 1 or depth > 5:
        print("recon-cli: depth must be between 1 and 5", file=sys.stderr)
        return 2
    if args.quota_mb < 1 or args.quota_mb > 500:
        print("recon-cli: --quota-mb must be between 1 and 500", file=sys.stderr)
        return 2

    script_args = [
        "--target",
        args.target,
        "--depth",
        str(depth),
        "--quota-mb",
        str(args.quota_mb),
        "--out-dir",
        args.out_dir,
    ]
    if args.ignore_robots:
        script_args.append("--ignore-robots")
    return _run_script("scripts/warc_crawl.py", script_args)


def _cmd_dns_sec(args: argparse.Namespace) -> int:
    return _run_script("scripts/dns_sec.py", ["--target", args.target, "--timeout", str(args.timeout)])


def _cmd_web_snapshot(args: argparse.Namespace) -> int:
    script_args = [
        "--target",
        args.target,
        "--out-dir",
        args.out_dir,
        "--timeout",
        str(args.timeout),
    ]
    if args.full_page:
        script_args.append("--full-page")
    return _run_script("scripts/web_snapshot.py", script_args)


def _cmd_warc_browser(args: argparse.Namespace) -> int:
    depth_raw = args.depth_pos if args.depth_pos is not None else args.depth
    try:
        depth = int(depth_raw)
    except (TypeError, ValueError):
        print(f"recon-cli: invalid depth {depth_raw!r}", file=sys.stderr)
        return 2
    if depth < 0 or depth > 3:
        print("recon-cli: warc-browser depth must be between 0 and 3", file=sys.stderr)
        return 2
    if args.max_pages < 1 or args.max_pages > 50:
        print("recon-cli: --max-pages must be between 1 and 50", file=sys.stderr)
        return 2
    return _run_script(
        "scripts/warc_browser.py",
        [
            "--target",
            args.target,
            "--depth",
            str(depth),
            "--max-pages",
            str(args.max_pages),
            "--out-dir",
            args.out_dir,
            "--timeout",
            str(args.timeout),
        ],
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recon-cli",
        description="Unified ODKN cli-sandbox entrypoint for crtsh_scanner reconnaissance utilities.",
    )
    sub = parser.add_subparsers(dest="tool", required=True)

    # Simple single-target tools
    for name, script_rel, help_text in (
        ("whois-bo", "scripts/whois_bo.py", "Query NIC.BO domains and subdomains (CSV stdout)"),
        ("curl", "scripts/curl.py", "Probe HTTP/HTTPS status and latency via curl (CSV stdout)"),
        ("ipguide", "scripts/ipguide.py", "Query IP/ASN/CIDR metadata via ip.guide (CSV stdout)"),
        ("open-rank", "scripts/open_rank.py", "Query OpenPageRank domain metrics (CSV stdout)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("target", help="Target domain, keyword, IP, or URL (pass after `--`)")
        p.set_defaults(handler=lambda a, s=script_rel: _cmd_simple(s, a))

    # Unified crt.sh (web HTTP or db PostgreSQL)
    p_crt = sub.add_parser("crtsh", help="Query crt.sh via HTTP (`--source web`) or PostgreSQL (`--source db`)")
    p_crt.add_argument("--source", choices=("web", "db"), default="web")
    p_crt.add_argument("--output-format", choices=("csv", "analysis-csv", "jsonl"), default="csv")
    p_crt.add_argument("--query-type", choices=("domain", "keyword"), default="domain")
    p_crt.add_argument("--exclude-expired", action="store_true")
    p_crt.add_argument("--extended", action="store_true")
    p_crt.add_argument("--db-limit", type=int, default=30000)
    p_crt.add_argument("--levels", type=int, default=None)
    p_crt.add_argument("target", help="Domain or keyword query (pass after `--`)")
    p_crt.set_defaults(handler=_cmd_crtsh)

    # DNS tools accepting optional positional record_type after `--`
    for name, script_rel, help_text in (
        ("dig", "scripts/dig.py", "Query structured DNS records via dig (CSV stdout)"),
        ("dnslookup", "scripts/dnslookup.py", "Query compact DNS records via dig +short/nslookup (CSV stdout)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--record-type", default=None, choices=ALLOWED_DNS_TYPES)
        p.add_argument("target", help="Target hostname or IP (pass after `--`)")
        p.add_argument("record_type_pos", nargs="?", default=None)
        p.set_defaults(handler=lambda a, s=script_rel: _cmd_dns(s, a))

    # Ping
    p_ping = sub.add_parser("ping", help="Measure ICMP RTT statistics via ping (CSV stdout)")
    p_ping.add_argument("--count", type=int, default=4)
    p_ping.add_argument("target", help="Target hostname or IP (pass after `--`)")
    p_ping.set_defaults(handler=_cmd_ping)

    # Traceroute
    p_tr = sub.add_parser("traceroute", help="Trace network hops via traceroute/tracepath (CSV stdout)")
    p_tr.add_argument("--max-hops", type=int, default=20)
    p_tr.add_argument("target", help="Target hostname or IP (pass after `--`)")
    p_tr.set_defaults(handler=_cmd_traceroute)

    # Wave 1: TLS audit
    p_tls = sub.add_parser("tls-audit", help="Inspect live TLS/SSL certificate and protocol (CSV stdout)")
    p_tls.add_argument("--port", type=int, default=443)
    p_tls.add_argument("--timeout", type=float, default=8.0)
    p_tls.add_argument("target", help="Target hostname or IP (pass after `--`)")
    p_tls.set_defaults(handler=_cmd_tls_audit)

    # Wave 1: Site metadata, security headers, well-known files & link graph
    p_meta = sub.add_parser("site-meta", help="Extract HTML metadata, security headers, and link graph (CSV stdout)")
    p_meta.add_argument("--timeout", type=float, default=12.0)
    p_meta.add_argument("--skip-well-known", action="store_true")
    p_meta.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_meta.set_defaults(handler=_cmd_site_meta)

    # Wave 1: Wappalyzer-style technology detection
    p_tech = sub.add_parser("tech-detect", help="Detect web technologies via local Wappalyzer-style signatures (CSV stdout)")
    p_tech.add_argument("--timeout", type=float, default=12.0)
    p_tech.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_tech.set_defaults(handler=_cmd_tech_detect)

    # Wave 1: Wayback CDX (read-only)
    p_wb_cdx = sub.add_parser("wayback-cdx", help="Query Wayback Machine CDX historical snapshots (CSV stdout)")
    p_wb_cdx.add_argument("--match-type", choices=("exact", "prefix", "host", "domain"), default="host")
    p_wb_cdx.add_argument("--limit", type=int, default=500)
    p_wb_cdx.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_wb_cdx.set_defaults(handler=_cmd_wayback_cdx)

    # Wave 1: Wayback Save Page Now
    p_wb_save = sub.add_parser("wayback-save", help="Submit URL to Wayback Machine Save Page Now (CSV stdout)")
    p_wb_save.add_argument("--capture-outlinks", action="store_true")
    p_wb_save.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_wb_save.set_defaults(handler=_cmd_wayback_save)

    # Wave 1: WARC crawl via GNU wget
    p_warc = sub.add_parser("warc-crawl", help="Archive website into ISO 28500 .warc.gz via wget (CSV manifest stdout)")
    p_warc.add_argument("--depth", type=int, default=1)
    p_warc.add_argument("--quota-mb", type=int, default=25)
    p_warc.add_argument("--out-dir", default="data/warc")
    p_warc.add_argument("--ignore-robots", action="store_true")
    p_warc.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_warc.add_argument("depth_pos", nargs="?", default=None, help="Optional crawl depth (1-5) after `--`")
    p_warc.set_defaults(handler=_cmd_warc_crawl)

    # Wave 1: DNS security & email hygiene
    p_dnssec = sub.add_parser("dns-sec", help="Audit SPF, DMARC, CAA, DNSSEC, MX, and NS records (CSV stdout)")
    p_dnssec.add_argument("--timeout", type=float, default=5.0)
    p_dnssec.add_argument("target", help="Target domain (pass after `--`)")
    p_dnssec.set_defaults(handler=_cmd_dns_sec)

    # Wave 2: Playwright web snapshot & third-party audit
    p_snap = sub.add_parser("web-snapshot", help="Capture rendered screenshot and third-party domains via Playwright (CSV stdout)")
    p_snap.add_argument("--out-dir", default="data/snapshots")
    p_snap.add_argument("--full-page", action="store_true")
    p_snap.add_argument("--timeout", type=int, default=25)
    p_snap.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_snap.set_defaults(handler=_cmd_web_snapshot)

    # Wave 2: Playwright JS-rendered WARC/1.1 archiver
    p_wb = sub.add_parser("warc-browser", help="Archive JS-rendered site into ISO 28500 WARC/1.1 via Playwright (CSV manifest stdout)")
    p_wb.add_argument("--depth", type=int, default=1)
    p_wb.add_argument("--max-pages", type=int, default=10)
    p_wb.add_argument("--out-dir", default="data/warc-browser")
    p_wb.add_argument("--timeout", type=int, default=25)
    p_wb.add_argument("target", help="Target URL or domain (pass after `--`)")
    p_wb.add_argument("depth_pos", nargs="?", default=None, help="Optional crawl depth (0-3) after `--`")
    p_wb.set_defaults(handler=_cmd_warc_browser)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
