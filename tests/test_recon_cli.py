"""Unit tests for recon_cli entrypoint, ODKN argv_template compatibility, and update_oci_digest."""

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


def test_simple_subcommands_delegate_after_double_dash(monkeypatch):
    captured = []

    def fake_run(cmd, check=False):
        captured.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    for tool, expected_script in (
        ("whois-bo", "scripts/whois_bo.py"),
        ("crtsh", "scripts/crtsh.py"),
        ("curl", "scripts/curl.py"),
        ("ipguide", "scripts/ipguide.py"),
        ("open-rank", "scripts/open_rank.py"),
    ):
        captured.clear()
        rc = recon_cli.main([tool, "--", "example.com"])
        assert rc == 0
        assert captured == [[sys.executable, str(REPO_ROOT / expected_script), "--target", "example.com"]]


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


def test_crtsh_scanner_streams_pure_csv_or_jsonl_to_stdout(monkeypatch, capsys):
    def fake_run(cmd, stdout=None, stderr=None, check=False):
        assert stdout is sys.stderr
        if "--analyze-csv" in cmd:
            out_path = Path(cmd[cmd.index("--analyze-csv") + 1])
            out_path.write_text("domain,level,first_seen,last_seen,is_active\nexample.com,2,2026-01-01,2027-01-01,Vigente\n", encoding="utf-8")
        elif "--jsonl" in cmd:
            out_path = Path(cmd[cmd.index("--jsonl") + 1])
            out_path.write_text('{"name_value": "example.com"}\n', encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", fake_run)

    rc = recon_cli.main(["crtsh-scanner", "--output-format", "analysis-csv", "--exclude-expired", "--", "example.com"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.startswith("domain,level,first_seen,last_seen,is_active\n")

    rc = recon_cli.main(["crtsh-scanner", "--output-format", "jsonl", "--exclude-expired", "--", "example.com"])
    assert rc == 0
    out = capsys.readouterr().out
    assert json.loads(out.strip()) == {"name_value": "example.com"}


def test_every_odkn_access_argv_template_parses_cleanly_in_recon_cli():
    access_dir = REPO_ROOT / ".odkn" / "access" / "datasets"
    files = sorted(access_dir.glob("*.access.json"))
    assert len(files) == 10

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
    assert len(doc["resources"]) == 2
    assert doc["resources"][1]["execution_mode"] == "oci-ro"
    assert doc["resources"][1]["container_image_digest"] == digest

    assert update_oci_digest.update_descriptors(tmp_path, "not-a-digest", mode="add") == 2
