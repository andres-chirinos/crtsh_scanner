"""Unit tests for recon_cli entrypoint, unified crtsh (web/db), ODKN argv_template compatibility, and update_oci_digest."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import recon_cli

REPO_ROOT = Path(__file__).resolve().parent.parent

_spec = importlib.util.spec_from_file_location(
    "update_oci_digest", REPO_ROOT / "scripts" / "update_oci_digest.py"
)
assert _spec and _spec.loader
update_oci_digest = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(update_oci_digest)

_scripts_dir = str(REPO_ROOT / "scripts")
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)
import crtsh as crtsh_script  # noqa: E402
import crtsh_engine  # noqa: E402


def test_simple_subcommands_delegate_after_double_dash(monkeypatch):
    captured = []

    def fake_run(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    for tool, expected_script in (
        ("whois-bo", "scripts/whois_bo.py"),
        ("curl", "scripts/curl.py"),
        ("ipguide", "scripts/ipguide.py"),
        ("open-rank", "scripts/open_rank.py"),
    ):
        captured.clear()
        rc = recon_cli.main([tool, "--", "example.com"])
        assert rc == 0
        assert captured == [[sys.executable, str(REPO_ROOT / expected_script), "--target", "example.com"]]


def test_crtsh_subcommand_delegates_web_and_db_modes(monkeypatch):
    captured = []

    def fake_run(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    rc = recon_cli.main(["crtsh", "--source", "web", "--output-format", "csv", "--", "umsa.bo"])
    assert rc == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/crtsh.py"),
        "--target",
        "umsa.bo",
        "--source",
        "web",
        "--query-type",
        "domain",
        "--output-format",
        "csv",
    ]

    rc = recon_cli.main(["crtsh", "--source", "db", "--output-format", "jsonl", "--db-limit", "500", "--", "umsa.bo"])
    assert rc == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/crtsh.py"),
        "--target",
        "umsa.bo",
        "--source",
        "db",
        "--query-type",
        "domain",
        "--output-format",
        "jsonl",
        "--db-limit",
        "500",
    ]


def test_crtsh_script_web_and_db_csv_and_jsonl_outputs(monkeypatch, capsys):
    # Test web CSV mode
    monkeypatch.setattr(
        crtsh_script,
        "lookup_crtsh_web",
        lambda q, query_type="domain", exclude_expired=False: {
            "ok": True,
            "status_code": 200,
            "data": [{"name_value": "www.example.com\napi.example.com"}],
        },
    )
    rc = crtsh_script.main(["--target", "example.com", "--source", "web", "--output-format", "csv"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "crt_source,crt_subdomain" in out
    assert ",web,api.example.com" in out
    assert ",web,www.example.com" in out

    # Test db CSV mode and jsonl mode using mocked engine
    def fake_get_subdomains(domain, args, extended=None):
        assert args.use_db is True
        crtsh_engine.ALL_CERTS_JSON.append({"name_value": "db.example.com"})
        crtsh_engine.update_domain_analysis("db.example.com", "2026-01-01T00:00:00Z", "2027-01-01T00:00:00Z")
        return {"db.example.com"}

    monkeypatch.setattr(crtsh_engine, "get_subdomains", fake_get_subdomains)

    rc = crtsh_script.main(["--target", "example.com", "--source", "db", "--output-format", "csv"])
    assert rc == 0
    out = capsys.readouterr().out
    assert ",db,db.example.com" in out

    rc = crtsh_script.main(["--target", "example.com", "--source", "db", "--output-format", "jsonl"])
    assert rc == 0
    out = capsys.readouterr().out
    assert json.loads(out.strip()) == {"name_value": "db.example.com"}

    rc = crtsh_script.main(["--target", "example.com", "--source", "db", "--output-format", "analysis-csv"])
    assert rc == 0
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert lines[0] == "domain,level,first_seen,last_seen,is_active"
    assert "db.example.com,2,2026-01-01,2027-01-01,Vigente" in lines[1]


def test_dns_subcommands_accept_positional_record_type_after_double_dash(monkeypatch):
    captured = []

    def fake_run(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    rc = recon_cli.main(["dig", "--", "example.com", "MX"])
    assert rc == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/dig.py"),
        "--target",
        "example.com",
        "--record-type",
        "MX",
    ]

    rc = recon_cli.main(["dnslookup", "--", "example.com", "TXT"])
    assert rc == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/dnslookup.py"),
        "--target",
        "example.com",
        "--record-type",
        "TXT",
    ]


def test_dns_subcommand_rejects_invalid_positional_record_type(capsys):
    rc = recon_cli.main(["dig", "--", "example.com", "INVALID"])
    assert rc == 2
    assert "invalid record_type" in capsys.readouterr().err


def test_ping_and_traceroute_bounds_and_delegation(monkeypatch):
    captured = []

    def fake_run(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    assert recon_cli.main(["ping", "--count", "4", "--", "1.1.1.1"]) == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/ping.py"),
        "--target",
        "1.1.1.1",
        "--count",
        "4",
    ]
    assert recon_cli.main(["ping", "--count", "99", "--", "1.1.1.1"]) == 2

    assert recon_cli.main(["traceroute", "--max-hops", "20", "--", "1.1.1.1"]) == 0
    assert captured[-1] == [
        sys.executable,
        str(REPO_ROOT / "scripts/traceroute.py"),
        "--target",
        "1.1.1.1",
        "--max-hops",
        "20",
    ]
    assert recon_cli.main(["traceroute", "--max-hops", "100", "--", "1.1.1.1"]) == 2


def test_every_odkn_access_argv_template_parses_cleanly_in_recon_cli():
    access_dir = REPO_ROOT / ".odkn" / "access" / "datasets"
    files = sorted(access_dir.glob("*.access.json"))
    assert len(files) == 16

    parser = recon_cli.build_parser()
    for path in files:
        doc = json.loads(path.read_text(encoding="utf-8"))
        for res in doc["resources"]:
            assert res["access_kind"] == "cli-sandbox"
            assert res["binary_id"] == "recon-cli"
            argv = []
            for item in res["argv_template"]:
                if isinstance(item, str):
                    argv.append(item)
                elif "enum" in item:
                    argv.append(item["enum"][0])
                else:
                    sample = "example.com"
                    if "pattern" in item:
                        assert re.match(item["pattern"], sample), f"{sample!r} did not match {item['pattern']} in {path}"
                    argv.append(sample)
            parsed = parser.parse_args(argv)
            assert parsed.target == "example.com"


def test_update_oci_digest_add_and_replace(tmp_path):
    sample_access = REPO_ROOT / ".odkn" / "access" / "datasets" / "crtsh.access.json"
    target = tmp_path / "crtsh.access.json"
    target.write_text(sample_access.read_text(encoding="utf-8"), encoding="utf-8")

    digest = "sha256:" + "a" * 64
    assert update_oci_digest.update_descriptors(tmp_path, digest, mode="add") == 0
    doc = json.loads(target.read_text(encoding="utf-8"))
    assert len(doc["resources"]) == 12
    oci_resources = [r for r in doc["resources"] if r["execution_mode"] == "oci-ro"]
    assert len(oci_resources) == 6
    assert all(r["container_image_digest"] == digest for r in oci_resources)

    assert update_oci_digest.update_descriptors(tmp_path, "not-a-digest", mode="add") == 2
