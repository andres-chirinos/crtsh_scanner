#!/usr/bin/env python3
"""Live TLS/SSL certificate inspector using stdlib ssl + cryptography.

Captures protocol version, cipher, validity, issuer, expiry, and SANs even when
the certificate is expired, self-signed, or has a hostname mismatch.
"""

from __future__ import annotations

import argparse
import datetime
import socket
import ssl
from typing import Any

from cryptography import x509
from cryptography.x509.oid import ExtensionOID, NameOID

from toolkit_utils import fail, get_targets, now_iso, print_csv, validate_host_target


def _parse_x509_der(der_bytes: bytes) -> dict[str, Any]:
    cert = x509.load_der_x509_certificate(der_bytes)

    subject_cn = ""
    for attr in cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME):
        subject_cn = str(attr.value)
        break

    issuer = ""
    for oid in (NameOID.ORGANIZATION_NAME, NameOID.COMMON_NAME):
        attrs = cert.issuer.get_attributes_for_oid(oid)
        if attrs:
            issuer = str(attrs[0].value)
            break

    not_before = cert.not_valid_before_utc
    not_after = cert.not_valid_after_utc
    now = datetime.datetime.now(datetime.timezone.utc)
    days_to_expiry = int((not_after - now).total_seconds() // 86400)

    sans: list[str] = []
    try:
        san_ext = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
        sans = [str(v) for v in san_ext.value.get_values_for_type(x509.DNSName)]
    except x509.ExtensionNotFound:
        pass

    return {
        "tls_subject_cn": subject_cn,
        "tls_issuer": issuer,
        "tls_not_before": not_before.isoformat(),
        "tls_not_after": not_after.isoformat(),
        "tls_days_to_expiry": days_to_expiry,
        "tls_san_count": len(sans),
        "tls_sans": ";".join(sans[:50]),
    }


def _fetch_tls_handshake(host: str, port: int, verify: bool, timeout: float) -> tuple[str, str, bytes]:
    if verify:
        ctx = ssl.create_default_context()
    else:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    with socket.create_connection((host, port), timeout=timeout) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
            version = ssock.version() or ""
            cipher_tuple = ssock.cipher()
            cipher = cipher_tuple[0] if cipher_tuple else ""
            der_bytes = ssock.getpeercert(binary_form=True) or b""
            return version, cipher, der_bytes


def audit_tls(target: str, port: int = 443, timeout: float = 8.0) -> dict[str, Any]:
    try:
        host = validate_host_target(target)
    except ValueError as exc:
        return {"ok": False, "status": "1", "error": str(exc)}

    cert_valid = False
    validation_error = ""
    version = ""
    cipher = ""
    der_bytes = b""

    try:
        version, cipher, der_bytes = _fetch_tls_handshake(host, port, verify=True, timeout=timeout)
        cert_valid = True
    except ssl.SSLCertVerificationError as exc:
        validation_error = str(exc)
        try:
            version, cipher, der_bytes = _fetch_tls_handshake(host, port, verify=False, timeout=timeout)
        except Exception as inner_exc:
            return {"ok": False, "status": "1", "error": str(inner_exc)}
    except Exception as exc:
        return {"ok": False, "status": "1", "error": str(exc)}

    parsed = _parse_x509_der(der_bytes) if der_bytes else {}
    return {
        "ok": True,
        "status": "0",
        "error": "",
        "tls_port": port,
        "tls_version": version,
        "tls_cipher": cipher,
        "tls_cert_valid": cert_valid,
        "tls_validation_error": validation_error,
        **parsed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Live TLS/SSL certificate inspector (CSV stdout)")
    parser.add_argument("--target", nargs="+", help="Host(s) or IP(s) to inspect")
    parser.add_argument("--file", help="File with list of targets (one per line)")
    parser.add_argument("--port", type=int, default=443, help="TLS port (default: 443)")
    parser.add_argument("--timeout", type=float, default=8.0, help="Connection timeout in seconds")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")
    if args.port < 1 or args.port > 65535:
        fail("port debe estar entre 1 y 65535")

    results = []
    for t in targets:
        out = audit_tls(t, port=args.port, timeout=args.timeout)
        payload = {
            "timestamp": now_iso(),
            "action": "tls_audit",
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
