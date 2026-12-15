"""Unit tests for Wave 2 browser tools (web_snapshot, warc_browser) and recon-cli delegation."""

from __future__ import annotations

import datetime
import gzip
import subprocess
import sys
from pathlib import Path

import recon_cli

REPO_ROOT = Path(__file__).resolve().parent.parent
_SCRIPTS = str(REPO_ROOT / "scripts")
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)

import warc_browser  # noqa: E402
import web_snapshot  # noqa: E402


def test_web_snapshot_extract_third_party_domains():
    third = web_snapshot.extract_third_party_domains(
        "https://portal.umsa.bo/inicio",
        [
            "https://portal.umsa.bo/app.js",
            "https://cdn.umsa.bo/logo.png",
            "https://fonts.googleapis.com/css2?family=Inter",
            "https://www.googletagmanager.com/gtag/js",
            "https://cdnjs.cloudflare.com/ajax/libs/jquery/3.7.1/jquery.min.js",
        ],
    )
    assert third == [
        "cdnjs.cloudflare.com",
        "fonts.googleapis.com",
        "www.googletagmanager.com",
    ]


def test_warc_browser_writes_valid_iso28500_gzip_and_cdx(tmp_path):
    warc_path = tmp_path / "umsa_browser.warc.gz"
    cdx_path = tmp_path / "umsa_browser.cdx"

    sha256, size = warc_browser.write_warc_archive(
        warc_path,
        cdx_path,
        [
            {
                "url": "https://umsa.bo/",
                "status": 200,
                "headers": {"content-type": "text/html; charset=utf-8", "server": "nginx"},
                "body": b"<html><body>Hola Bolivia</body></html>",
                "timestamp": datetime.datetime(2026, 12, 15, 19, 35, 0, tzinfo=datetime.timezone.utc),
            },
            {
                "url": "https://umsa.bo/app.js",
                "status": 200,
                "headers": {"content-type": "application/javascript"},
                "body": b"console.log('ok');",
                "timestamp": datetime.datetime(2026, 12, 15, 19, 35, 1, tzinfo=datetime.timezone.utc),
            },
        ],
    )

    assert len(sha256) == 64
    assert size > 0

    raw = gzip.decompress(warc_path.read_bytes()).decode("utf-8", errors="replace")
    assert "WARC/1.1" in raw
    assert "WARC-Type: warcinfo" in raw
    assert "WARC-Type: response" in raw
    assert "WARC-Target-URI: https://umsa.bo/" in raw
    assert "WARC-Target-URI: https://umsa.bo/app.js" in raw
    assert "Hola Bolivia" in raw

    cdx_lines = cdx_path.read_text(encoding="utf-8").splitlines()
    assert cdx_lines[0].startswith(" CDX ")
    assert len(cdx_lines) == 3
    assert "https://umsa.bo/" in cdx_lines[1]
    assert "https://umsa.bo/app.js" in cdx_lines[2]


def test_recon_cli_wave2_delegation_and_bounds(monkeypatch):
    captured = []
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda cmd, check=False: (captured.append(cmd), subprocess.CompletedProcess(cmd, 0))[1],
    )

    assert recon_cli.main(["web-snapshot", "--full-page", "--", "https://umsa.bo"]) == 0
    assert "scripts/web_snapshot.py" in captured[-1][1]
    assert "--full-page" in captured[-1]

    assert recon_cli.main(["warc-browser", "--max-pages", "10", "--", "https://umsa.bo", "2"]) == 0
    assert "scripts/warc_browser.py" in captured[-1][1]
    assert "--depth" in captured[-1] and "2" in captured[-1]

    assert recon_cli.main(["warc-browser", "--", "https://umsa.bo", "9"]) == 2
    assert recon_cli.main(["warc-browser", "--max-pages", "99", "--", "https://umsa.bo", "1"]) == 2
