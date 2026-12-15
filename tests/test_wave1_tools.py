"""Unit tests for Wave 1 web reconnaissance, security, and archiving utilities."""

from __future__ import annotations

import datetime
import io
import json
import ssl
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

import recon_cli

REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = str(REPO_ROOT / "scripts")
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

import dns_sec  # noqa: E402
import site_meta  # noqa: E402
import tech_detect  # noqa: E402
import tls_audit  # noqa: E402
import warc_crawl  # noqa: E402
import wayback_cdx  # noqa: E402
import wayback_save  # noqa: E402
import whois_bo  # noqa: E402


def _make_self_signed_der(cn: str = "umsa.bo", days_valid: int = -5) -> bytes:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name(
        [
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "UMSA Test CA"),
            x509.NameAttribute(NameOID.COMMON_NAME, cn),
        ]
    )
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=30))
        .not_valid_after(now + datetime.timedelta(days=days_valid))
        .add_extension(
            x509.SubjectAlternativeName([x509.DNSName(cn), x509.DNSName(f"www.{cn}")]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )
    return cert.public_bytes(serialization.Encoding.DER)


def test_whois_bo_extract_root_and_normalize():
    assert whois_bo.extract_bo_root("www.umsa.edu.bo") == "umsa"
    assert whois_bo.extract_bo_root("https://portal.gob.bo/inicio") == "portal"
    assert whois_bo.extract_bo_root("umsa.bo") == "umsa"
    assert whois_bo.extract_bo_root("umsa") == "umsa"

    norm = whois_bo.normalize_whois_item(
        {
            "dominio": "umsa.bo",
            "estado": "Registrado",
            "precio": "Bs 280",
            "detalles": {
                "Titular del Dominio": {
                    "Titular del Dominio": "Universidad Mayor de San Andres",
                    "Correo electrónico": "nic@umsa.bo",
                    "País": "Bolivia",
                    "Ciudad": "La Paz",
                    "Celular o Teléfono": "+591 2 2440000",
                },
                "Servidores DNS": {"DNS1": "ns1.umsa.bo", "DNS2": "ns2.umsa.bo"},
                "Otros Datos": {
                    "Fecha de Reserva": "2001-01-01",
                    "Fecha de corte": "2027-01-01",
                    "Estado": "Activo",
                    "Observación Extra": "Dato prueba",
                },
            },
        }
    )
    assert norm["whois_dominio"] == "umsa.bo"
    assert norm["whois_estado"] == "Activo"
    assert norm["whois_titular"] == "Universidad Mayor de San Andres"
    assert norm["whois_email"] == "nic@umsa.bo"
    assert norm["whois_dns1"] == "ns1.umsa.bo"
    assert norm["whois_fecha_corte"] == "2027-01-01"
    assert norm["whois_extra_observacion_extra"] == "Dato prueba"


def test_tls_audit_parses_expired_cert_on_verification_failure(monkeypatch):
    expired_der = _make_self_signed_der("expirado.gob.bo", days_valid=-10)

    def fake_handshake(host, port, verify, timeout):
        if verify:
            raise ssl.SSLCertVerificationError("certificate has expired")
        return "TLSv1.3", "TLS_AES_256_GCM_SHA384", expired_der

    monkeypatch.setattr(tls_audit, "_fetch_tls_handshake", fake_handshake)
    res = tls_audit.audit_tls("expirado.gob.bo", port=443)
    assert res["ok"] is True
    assert res["tls_cert_valid"] is False
    assert "expired" in res["tls_validation_error"]
    assert res["tls_issuer"] == "UMSA Test CA"
    assert res["tls_days_to_expiry"] < 0
    assert res["tls_san_count"] == 2
    assert "www.expirado.gob.bo" in res["tls_sans"]


def test_tech_detect_matches_bolivian_stack_signatures():
    sigs = tech_detect.load_signatures(tech_detect.DEFAULT_SIGNATURES)
    html = """
    <html lang="es">
      <head>
        <meta name="generator" content="WordPress 6.5.2">
        <script src="/wp-content/themes/bo/jquery-3.7.1.min.js"></script>
      </head>
      <body><script src="https://www.googletagmanager.com/gtag/js?id=G-ABCDEF12"></script></body>
    </html>
    """
    detected = tech_detect.match_technologies(
        headers={"Server": "nginx/1.24.0", "X-Powered-By": "PHP/8.2.1", "CF-RAY": "abc-LPB"},
        cookies={"PHPSESSID": "123"},
        html=html,
        signatures=sigs,
    )
    by_name = {d["tech_name"]: d for d in detected}
    assert "WordPress" in by_name and by_name["WordPress"]["tech_version"] == "6.5.2"
    assert "Nginx" in by_name and by_name["Nginx"]["tech_version"] == "1.24.0"
    assert "PHP" in by_name and by_name["PHP"]["tech_version"] == "8.2.1"
    assert "Cloudflare" in by_name
    assert "jQuery" in by_name
    assert "Google Analytics" in by_name


def test_site_meta_extracts_headers_and_external_graph(monkeypatch):
    fake_resp = SimpleNamespace(
        url="https://ejemplo.gob.bo/",
        status_code=200,
        headers={
            "Content-Type": "text/html; charset=utf-8",
            "Server": "nginx",
            "Strict-Transport-Security": "max-age=31536000",
            "X-Frame-Options": "DENY",
        },
        text="""
        <html lang="es-BO">
          <head>
            <title>Portal Bolivia</title>
            <meta name="description" content="Sitio oficial de prueba">
            <link rel="alternate" type="application/rss+xml" href="/feed.xml">
          </head>
          <body>
            <a href="/acerca">Interno</a>
            <a href="https://agetic.gob.bo/datos">AGETIC</a>
            <a href="https://fonts.googleapis.com/css">Fonts</a>
          </body>
        </html>
        """,
    )
    monkeypatch.setattr(site_meta, "_fetch_page", lambda session, target, timeout: fake_resp)
    monkeypatch.setattr(site_meta, "_probe_well_known", lambda session, origin, path, timeout: path == "/robots.txt")

    res = site_meta.inspect_site_meta("ejemplo.gob.bo")
    assert res["ok"] is True
    assert res["meta_title"] == "Portal Bolivia"
    assert res["meta_html_lang"] == "es-BO"
    assert res["meta_has_hsts"] is True
    assert res["meta_has_csp"] is False
    assert res["meta_has_robots_txt"] is True
    assert res["meta_has_sitemap_xml"] is False
    assert res["meta_internal_links_count"] == 1
    assert res["meta_external_links_count"] == 2
    assert "agetic.gob.bo" in res["meta_external_domains"]
    assert "feed.xml" in res["meta_rss_feeds"]


def test_wayback_cdx_and_save_mocked(monkeypatch):
    cdx_json = json.dumps(
        [
            ["timestamp", "original", "statuscode", "mimetype"],
            ["20180101000000", "https://umsa.bo/", "200", "text/html"],
            ["20260115120000", "https://umsa.bo/", "200", "text/html"],
        ]
    ).encode("utf-8")

    class FakeResp:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return cdx_json

    monkeypatch.setattr(wayback_cdx, "urlopen", lambda req, timeout=20.0: FakeResp())
    cdx = wayback_cdx.query_wayback_cdx("umsa.bo")
    assert cdx["ok"] is True
    assert cdx["wb_total_snapshots"] == 2
    assert cdx["wb_first_capture"] == "20180101000000"
    assert cdx["wb_last_capture"] == "20260115120000"
    assert cdx["wb_status_200_count"] == 2

    class FakePostResp:
        status_code = 200
        headers = {
            "Content-Type": "application/json",
            "Content-Location": "/web/20261215120000/https://umsa.bo/",
        }
        text = "{}"

        def json(self):
            return {"job_id": "spn2-abc123", "timestamp": "20261215120000"}

    monkeypatch.setattr(wayback_save.requests, "post", lambda *a, **kw: FakePostResp())
    saved = wayback_save.save_to_wayback("umsa.bo")
    assert saved["ok"] is True
    assert saved["wb_job_id"] == "spn2-abc123"
    assert saved["wb_archived_url"] == "https://web.archive.org/web/20261215120000/https://umsa.bo/"


def test_warc_crawl_builds_manifest_and_sha256(monkeypatch, tmp_path):
    def fake_run_command(cmd, timeout):
        prefix = next(arg.split("=", 1)[1] for arg in cmd if arg.startswith("--warc-file="))
        Path(f"{prefix}.warc.gz").write_bytes(b"fake-warc-gz-content")
        Path(f"{prefix}.cdx").write_text(
            " CDX N b a m s k r M S V g\nbo,umsa)/ 20261215 https://umsa.bo/ text/html 200 - - - 100 0 x.warc.gz\n",
            encoding="utf-8",
        )
        return {"ok": True, "returncode": 0, "stdout": "", "stderr": ""}

    monkeypatch.setattr(warc_crawl, "ensure_command", lambda name: "/usr/bin/wget")
    monkeypatch.setattr(warc_crawl, "run_command", fake_run_command)

    res = warc_crawl.crawl_to_warc("https://umsa.bo", depth=2, quota_mb=10, out_dir=tmp_path)
    assert res["ok"] is True
    assert res["warc_depth"] == 2
    assert len(res["warc_sha256"]) == 64
    assert res["warc_bytes"] == len(b"fake-warc-gz-content")
    assert res["warc_pages_captured"] == 1


def test_dns_sec_audits_spf_dmarc_caa_dnssec(monkeypatch):
    records = {
        ("umsa.bo", "TXT"): ["v=spf1 include:_spf.google.com ~all"],
        ("_dmarc.umsa.bo", "TXT"): ["v=DMARC1; p=quarantine; rua=mailto:dmarc@umsa.bo"],
        ("umsa.bo", "CAA"): ['0 issue "letsencrypt.org"'],
        ("umsa.bo", "DNSKEY"): ["257 3 13 abc"],
        ("umsa.bo", "DS"): [],
        ("umsa.bo", "MX"): ["10 aspmx.l.google.com."],
        ("umsa.bo", "NS"): ["ns1.umsa.bo."],
    }
    monkeypatch.setattr(dns_sec, "_query_records", lambda resolver, name, rdtype: records.get((name, rdtype), []))

    res = dns_sec.audit_dns_sec("umsa.bo")
    assert res["ok"] is True
    assert res["dns_has_spf"] is True
    assert res["dns_has_dmarc"] is True
    assert res["dns_dmarc_policy"] == "quarantine"
    assert res["dns_has_caa"] is True
    assert res["dns_has_dnssec"] is True
    assert "ns1.umsa.bo." in res["dns_ns_hosts"]


def test_recon_cli_wave1_delegation(monkeypatch):
    captured = []
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd, check=False: (captured.append(cmd), subprocess.CompletedProcess(cmd, 0))[1],
    )

    assert recon_cli.main(["tls-audit", "--port", "443", "--", "umsa.bo"]) == 0
    assert "scripts/tls_audit.py" in captured[-1][1]

    assert recon_cli.main(["site-meta", "--", "https://umsa.bo"]) == 0
    assert "scripts/site_meta.py" in captured[-1][1]

    assert recon_cli.main(["tech-detect", "--", "https://umsa.bo"]) == 0
    assert "scripts/tech_detect.py" in captured[-1][1]

    assert recon_cli.main(["wayback-cdx", "--match-type", "host", "--", "umsa.bo"]) == 0
    assert "scripts/wayback_cdx.py" in captured[-1][1]

    assert recon_cli.main(["wayback-save", "--", "https://umsa.bo"]) == 0
    assert "scripts/wayback_save.py" in captured[-1][1]

    assert recon_cli.main(["warc-crawl", "--quota-mb", "25", "--", "https://umsa.bo", "2"]) == 0
    assert "scripts/warc_crawl.py" in captured[-1][1]
    assert "--depth" in captured[-1] and "2" in captured[-1]

    assert recon_cli.main(["dns-sec", "--", "umsa.bo"]) == 0
    assert "scripts/dns_sec.py" in captured[-1][1]
