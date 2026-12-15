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
    p_crt = sub.add_parser(
        "crtsh",
        help="Query crt.sh via HTTP (`--source web`) or PostgreSQL (`--source db`)",
    )
    p_crt.add_argument(
        "--source",
        choices=("web", "db"),
        default="web",
        help="crt.sh backend: 'web' (HTTP API) or 'db' (PostgreSQL). Default: web",
    )
    p_crt.add_argument(
        "--output-format",
        choices=("csv", "analysis-csv", "jsonl"),
        default="csv",
        help="Output format written to stdout (default: csv)",
    )
    p_crt.add_argument(
        "--query-type",
        choices=("domain", "keyword"),
        default="domain",
        help="Query mode (default: domain)",
    )
    p_crt.add_argument("--exclude-expired", action="store_true", help="Exclude expired certificates")
    p_crt.add_argument("--extended", action="store_true", help="Include extended wildcard search")
    p_crt.add_argument("--db-limit", type=int, default=30000, help="PostgreSQL record limit (--source db)")
    p_crt.add_argument("--levels", type=int, default=None, help="Allowed extra subdomain levels")
    p_crt.add_argument("target", help="Domain or keyword query (pass after `--`)")
    p_crt.set_defaults(handler=_cmd_crtsh)

    # DNS tools accepting optional positional record_type after `--`
    for name, script_rel, help_text in (
        ("dig", "scripts/dig.py", "Query structured DNS records via dig (CSV stdout)"),
        ("dnslookup", "scripts/dnslookup.py", "Query compact DNS records via dig +short/nslookup (CSV stdout)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument(
            "--record-type",
            default=None,
            choices=ALLOWED_DNS_TYPES,
            help="DNS record type (default: A)",
        )
        p.add_argument("target", help="Target hostname or IP (pass after `--`)")
        p.add_argument(
            "record_type_pos",
            nargs="?",
            default=None,
            help="Optional DNS record type passed positionally after `--`",
        )
        p.set_defaults(handler=lambda a, s=script_rel: _cmd_dns(s, a))

    # Ping
    p_ping = sub.add_parser("ping", help="Measure ICMP RTT statistics via ping (CSV stdout)")
    p_ping.add_argument("--count", type=int, default=4, help="ICMP packet count (1-20, default: 4)")
    p_ping.add_argument("target", help="Target hostname or IP (pass after `--`)")
    p_ping.set_defaults(handler=_cmd_ping)

    # Traceroute
    p_tr = sub.add_parser("traceroute", help="Trace network hops via traceroute/tracepath (CSV stdout)")
    p_tr.add_argument("--max-hops", type=int, default=20, help="Maximum hops (1-64, default: 20)")
    p_tr.add_argument("target", help="Target hostname or IP (pass after `--`)")
    p_tr.set_defaults(handler=_cmd_traceroute)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
