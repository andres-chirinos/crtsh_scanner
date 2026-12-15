#!/usr/bin/env python3
"""Unified crt.sh discovery script supporting both HTTP (`--source web`) and
PostgreSQL (`--source db`) backends with standardized CSV, analysis-CSV, or JSONL stdout.
"""

from __future__ import annotations

import argparse
import contextlib
import csv
import datetime
import json
import sys
import tempfile
from types import SimpleNamespace
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import crtsh_engine
from toolkit_utils import fail, get_targets, now_iso, print_csv


def lookup_crtsh_web(query: str, query_type: str = "domain", exclude_expired: bool = False):
    safe_query = query.strip()
    if not safe_query:
        return {"ok": False, "error": "El parametro target es requerido"}

    q_val = f"%{safe_query}%" if query_type == "keyword" else f"%.{safe_query}"
    params_dict = {"q": q_val, "output": "json"}
    if exclude_expired:
        params_dict["exclude"] = "expired"

    params = urlencode(params_dict)
    req = Request(
        url=f"https://crt.sh/?{params}",
        headers={"accept": "application/json", "user-agent": "crtsh-toolkit/0.2"},
    )

    try:
        with urlopen(req, timeout=60) as response:
            raw = response.read().decode("utf-8")
            data = json.loads(raw)
            return {"ok": True, "status_code": response.status, "data": data}
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return {"ok": False, "status_code": exc.code, "error": body}
    except (URLError, TimeoutError) as exc:
        return {"ok": False, "status_code": None, "error": f"Error de red o timeout: {exc}"}
    except json.JSONDecodeError:
        return {"ok": False, "status_code": 200, "error": "Respuesta no JSON"}
    except Exception as exc:
        return {"ok": False, "status_code": None, "error": f"Error inesperado: {exc}"}


def _build_engine_args(args: argparse.Namespace, state_dir: str) -> SimpleNamespace:
    return SimpleNamespace(
        domain=None,
        keyword=None,
        extended=args.extended,
        exclude_expired=args.exclude_expired,
        uncached=args.uncached,
        use_db=(args.source == "db"),
        db_limit=args.db_limit,
        levels=args.levels,
        state_dir=state_dir,
    )


def _run_engine(targets: list[str], args: argparse.Namespace) -> tuple[dict[str, set[str]], list[dict], dict]:
    crtsh_engine.ALL_CERTS_JSON.clear()
    crtsh_engine.DOMAIN_ANALYSIS.clear()

    per_target: dict[str, set[str]] = {}
    with tempfile.TemporaryDirectory(prefix="crtsh-state-") as tmp_state:
        state_dir = args.state_dir or tmp_state
        engine_args = _build_engine_args(args, state_dir)

        with contextlib.redirect_stdout(sys.stderr):
            for t in targets:
                if args.query_type == "keyword":
                    found = crtsh_engine.get_subdomains_by_keyword(t, engine_args)
                else:
                    if args.extended:
                        found = crtsh_engine.get_subdomains(t, engine_args, extended=False).union(
                            crtsh_engine.get_subdomains(t, engine_args)
                        )
                    else:
                        found = crtsh_engine.get_subdomains(t, engine_args, extended=False)
                per_target[t] = set(found)

    return per_target, list(crtsh_engine.ALL_CERTS_JSON), dict(crtsh_engine.DOMAIN_ANALYSIS)


def _emit_analysis_csv(analysis_data: dict) -> None:
    now = datetime.datetime.now(datetime.timezone.utc)
    writer = csv.writer(sys.stdout)
    writer.writerow(["domain", "level", "first_seen", "last_seen", "is_active"])
    for domain, data in sorted(analysis_data.items()):
        fs = data["first_seen"].date().isoformat() if data.get("first_seen") else ""
        ls = data["last_seen"].date().isoformat() if data.get("last_seen") else ""
        active = "Vigente" if data.get("last_seen") and data["last_seen"] > now else "Expirado"
        writer.writerow([domain, data["level"], fs, ls, active])


def _emit_jsonl(records: list[dict]) -> None:
    for item in records:
        sys.stdout.write(json.dumps(item, default=str) + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Consulta unificada de subdominios y certificados en crt.sh (modo web HTTP o db PostgreSQL)."
    )
    parser.add_argument("--target", nargs="+", help="Uno o multiples dominios o palabras clave.")
    parser.add_argument("--file", help="Archivo con lista de targets (uno por linea).")
    parser.add_argument(
        "--source",
        choices=("web", "db"),
        default="web",
        help="Fuente de consulta en crt.sh: 'web' (HTTP API) o 'db' (PostgreSQL directo). Default: web",
    )
    parser.add_argument(
        "--query-type",
        choices=("domain", "keyword"),
        default="domain",
        help="Tipo de busqueda: 'domain' o 'keyword'. Default: domain",
    )
    parser.add_argument(
        "--output-format",
        choices=("csv", "analysis-csv", "jsonl"),
        default="csv",
        help="Formato emitido por stdout: 'csv' (toolkit), 'analysis-csv' o 'jsonl'. Default: csv",
    )
    parser.add_argument("--exclude-expired", action="store_true", help="Excluir certificados expirados.")
    parser.add_argument("--extended", action="store_true", help="Incluir busquedas wildcard extendidas.")
    parser.add_argument("--uncached", action="store_true", help="Solo certificados no vistos previamente.")
    parser.add_argument("--db-limit", type=int, default=30000, help="Limite de registros en --source db.")
    parser.add_argument("--levels", type=int, default=None, help="Niveles extra de subdominios permitidos.")
    parser.add_argument("--state-dir", default=None, help="Directorio de estado para --uncached.")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    # Structured analysis-csv and jsonl always use crtsh_engine (supports both web & db).
    if args.output_format in ("analysis-csv", "jsonl"):
        _, certs_json, analysis_data = _run_engine(targets, args)
        if args.output_format == "analysis-csv":
            _emit_analysis_csv(analysis_data)
        else:
            _emit_jsonl(certs_json)
        return 0

    # Standard toolkit CSV output
    results = []
    if args.source == "db":
        try:
            per_target, _, _ = _run_engine(targets, args)
        except SystemExit as exc:
            for t in targets:
                results.append(
                    {
                        "timestamp": now_iso(),
                        "action": "crtsh",
                        "target": t,
                        "ok": False,
                        "status": "",
                        "error": str(exc),
                        "crt_source": "db",
                    }
                )
            print_csv(results)
            return 0

        for t in targets:
            subdomains = sorted(per_target.get(t, set()))
            payload = {
                "timestamp": now_iso(),
                "action": "crtsh",
                "target": t,
                "ok": True,
                "status": 200,
                "error": "",
                "crt_source": "db",
            }
            if not subdomains:
                results.append(payload)
            else:
                for sub in subdomains:
                    row = payload.copy()
                    row["crt_subdomain"] = sub
                    results.append(row)
        print_csv(results)
        return 0

    # Default: web HTTP API
    for t in targets:
        out = lookup_crtsh_web(t, query_type=args.query_type, exclude_expired=args.exclude_expired)
        payload = {
            "timestamp": now_iso(),
            "action": "crtsh",
            "target": t,
            "ok": out.get("ok", False),
            "status": out.get("status_code", ""),
            "error": out.get("error", ""),
            "crt_source": "web",
        }
        if payload["ok"]:
            data = out.get("data", [])
            if isinstance(data, list):
                subdomains = set()
                for cert in data:
                    name_value = cert.get("name_value", "")
                    for name in name_value.split("\n"):
                        clean_name = name.strip().lower()
                        if clean_name:
                            subdomains.add(clean_name)
                if not subdomains:
                    results.append(payload)
                else:
                    for sub in sorted(subdomains):
                        row = payload.copy()
                        row["crt_subdomain"] = sub
                        results.append(row)
            else:
                payload["crt_raw_data"] = json.dumps(data)
                results.append(payload)
        else:
            results.append(payload)

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
