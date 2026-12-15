#!/usr/bin/env python3
"""DNS security and email hygiene auditor (SPF, DMARC, CAA, DNSSEC, MX, NS) via dnspython."""

from __future__ import annotations

import argparse
import re
from typing import Any

import dns.exception
import dns.resolver

from toolkit_utils import fail, get_targets, now_iso, print_csv, validate_host_target


def _query_records(resolver: dns.resolver.Resolver, name: str, rdtype: str) -> list[str]:
    try:
        answers = resolver.resolve(name, rdtype)
        return [r.to_text().strip('"') for r in answers]
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, dns.exception.Timeout):
        return []
    except Exception:
        return []


def audit_dns_sec(target: str, timeout: float = 5.0) -> dict[str, Any]:
    try:
        host = validate_host_target(target)
    except ValueError as exc:
        return {"ok": False, "status": "1", "error": str(exc)}

    resolver = dns.resolver.Resolver()
    resolver.timeout = timeout
    resolver.lifetime = timeout * 2

    txt_records = _query_records(resolver, host, "TXT")
    spf_records = [r for r in txt_records if "v=spf1" in r.lower()]
    spf_record = spf_records[0] if spf_records else ""

    dmarc_txts = _query_records(resolver, f"_dmarc.{host}", "TXT")
    dmarc_records = [r for r in dmarc_txts if "v=dmarc1" in r.lower()]
    dmarc_record = dmarc_records[0] if dmarc_records else ""
    dmarc_policy = ""
    if dmarc_record:
        m = re.search(r"\bp\s*=\s*([a-zA-Z]+)", dmarc_record)
        if m:
            dmarc_policy = m.group(1).lower()

    caa_records = _query_records(resolver, host, "CAA")
    dnskey_records = _query_records(resolver, host, "DNSKEY")
    ds_records = _query_records(resolver, host, "DS")
    mx_records = _query_records(resolver, host, "MX")
    ns_records = _query_records(resolver, host, "NS")

    return {
        "ok": True,
        "status": "0",
        "error": "",
        "dns_has_spf": bool(spf_record),
        "dns_spf_record": spf_record,
        "dns_has_dmarc": bool(dmarc_record),
        "dns_dmarc_policy": dmarc_policy,
        "dns_dmarc_record": dmarc_record,
        "dns_has_caa": bool(caa_records),
        "dns_caa_records": ";".join(caa_records[:10]),
        "dns_has_dnssec": bool(dnskey_records or ds_records),
        "dns_mx_hosts": ";".join(sorted(mx_records)[:20]),
        "dns_ns_hosts": ";".join(sorted(ns_records)[:20]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DNS security & email hygiene audit (SPF/DMARC/CAA/DNSSEC)")
    parser.add_argument("--target", nargs="+", help="Domain(s) to audit")
    parser.add_argument("--file", help="File with list of domains")
    parser.add_argument("--timeout", type=float, default=5.0, help="DNS query timeout in seconds")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    for t in targets:
        out = audit_dns_sec(t, timeout=args.timeout)
        payload = {
            "timestamp": now_iso(),
            "action": "dns_sec",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status", "1"),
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
