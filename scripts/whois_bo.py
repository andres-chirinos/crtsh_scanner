#!/usr/bin/env python3
import argparse
import json
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from toolkit_utils import fail, get_targets, now_iso, print_csv

try:
    from publicsuffixlist import PublicSuffixList
except ModuleNotFoundError:
    PublicSuffixList = None

prefixes = (
    "bo", "com.bo", "edu.bo", "gob.bo", "int.bo", "org.bo", "net.bo", "mil.bo", "tv.bo", "web.bo",
    "academia.bo", "agro.bo", "arte.bo", "blog.bo", "bolivia.bo", "ciencia.bo", "cooperativa.bo",
    "democracia.bo", "deporte.bo", "ecologia.bo", "economia.bo", "empresa.bo", "indigena.bo",
    "industria.bo", "info.bo", "medicina.bo", "movimiento.bo", "musica.bo", "natural.bo",
    "nombre.bo", "noticias.bo", "patria.bo", "politica.bo", "profesional.bo", "plurinacional.bo",
    "pueblo.bo", "revista.bo", "salud.bo", "tecnologia.bo", "tksat.bo", "transporte.bo",
    "wiki.bo", "ai.bo", "ia.bo",
)

_SORTED_PREFIXES = sorted(prefixes, key=len, reverse=True)
_PSL = PublicSuffixList() if PublicSuffixList else None

HANDLED_DETAIL_KEYS = {
    "Titular del Dominio": {
        "Titular del Dominio",
        "Correo electrónico",
        "País",
        "Ciudad",
        "Celular o Teléfono",
    },
    "Contacto Administrativo": {"Nombre Completo"},
    "Contacto Técnico": {"Nombre Completo"},
    "Contacto Financiero": {"Nombre Completo"},
    "Servidores DNS": {"DNS1", "DNS2"},
    "Otros Datos": {"Fecha de Reserva", "Fecha de corte", "Estado"},
}


def extract_bo_root(raw_target: str) -> str:
    """Extract the registrable base label for a .bo domain or keyword.

    Examples:
      'www.umsa.edu.bo' -> 'umsa'
      'umsa.bo'         -> 'umsa'
      'umsa'            -> 'umsa'
    """
    value = raw_target.strip().lower().rstrip(".")
    value = re.sub(r"^https?://", "", value).split("/")[0].split(":")[0]
    if not value:
        return ""

    for suffix in _SORTED_PREFIXES:
        token = f".{suffix}"
        if value.endswith(token):
            remainder = value[: -len(token)]
            if remainder:
                return remainder.split(".")[-1]

    if _PSL is not None and "." in value:
        priv = _PSL.privatesuffix(value)
        if priv:
            return priv.split(".")[0]

    return value.split(".")[0]


def clean_key(key: str) -> str:
    k = key.lower().strip().replace(" ", "_").replace(":", "")
    for src, dst in (
        (r"[áäà]", "a"),
        (r"[éëè]", "e"),
        (r"[íïì]", "i"),
        (r"[óöò]", "o"),
        (r"[úüù]", "u"),
        (r"ñ", "n"),
    ):
        k = re.sub(src, dst, k)
    k = re.sub(r"[^a-z0-9_]", "", k)
    k = re.sub(r"_+", "_", k).strip("_")
    return k or "field"


def normalize_whois_item(item: dict) -> dict:
    """Map NIC.BO scraped item into stable normalized CSV columns."""
    details = item.get("detalles") or {}
    if not isinstance(details, dict):
        details = {}

    titular_info = details.get("Titular del Dominio") or {}
    admin_info = details.get("Contacto Administrativo") or {}
    tech_info = details.get("Contacto Técnico") or {}
    fin_info = details.get("Contacto Financiero") or {}
    dns_info = details.get("Servidores DNS") or {}
    otros_info = details.get("Otros Datos") or {}

    estado = otros_info.get("Estado", "") or item.get("estado", "")

    normalized = {
        "whois_dominio": item.get("dominio", ""),
        "whois_estado": estado,
        "whois_precio": item.get("precio", ""),
        "whois_titular": titular_info.get("Titular del Dominio", ""),
        "whois_email": titular_info.get("Correo electrónico", ""),
        "whois_pais": titular_info.get("País", ""),
        "whois_ciudad": titular_info.get("Ciudad", ""),
        "whois_telefono": titular_info.get("Celular o Teléfono", ""),
        "whois_contacto_admin": admin_info.get("Nombre Completo", ""),
        "whois_contacto_tecnico": tech_info.get("Nombre Completo", ""),
        "whois_contacto_financiero": fin_info.get("Nombre Completo", ""),
        "whois_dns1": dns_info.get("DNS1", ""),
        "whois_dns2": dns_info.get("DNS2", ""),
        "whois_fecha_reserva": otros_info.get("Fecha de Reserva", ""),
        "whois_fecha_corte": otros_info.get("Fecha de corte", ""),
        "whois_raw_json": json.dumps(details, ensure_ascii=False) if details else "",
    }

    for category, subdict in details.items():
        if not isinstance(subdict, dict):
            continue
        handled = HANDLED_DETAIL_KEYS.get(category, set())
        for k, v in subdict.items():
            if k in handled:
                continue
            col = f"whois_extra_{clean_key(k)}"
            if col not in normalized:
                normalized[col] = v

    return normalized


def get_domain_details(session, detail_url):
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:149.0) Gecko/20100101 Firefox/149.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Referer": "https://nic.bo/dominio_buscar.php",
    }
    response = session.get(detail_url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")
    table = soup.find("table")
    if not table:
        return {}

    details = {}
    current_category = "General"

    for row in table.find_all("tr"):
        cells = [td.text.strip() for td in row.find_all(["td", "th"])]
        if not cells:
            continue

        if len(cells) == 1:
            current_category = cells[0]
            details[current_category] = {}
        elif len(cells) >= 2:
            key = cells[0].rstrip(" :")
            value = cells[1]
            if current_category not in details:
                details[current_category] = {}
            details[current_category][key] = value

    return details


def get_whois_bo(dominio, subdominio=".bo", session=None):
    url_search = "https://nic.bo/dominio_buscar.php#buscar"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:149.0) Gecko/20100101 Firefox/149.0",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Content-Type": "application/x-www-form-urlencoded",
        "Origin": "https://nic.bo",
        "Referer": "https://nic.bo/",
    }
    data = {
        "dominio": dominio,
        "subdominio": subdominio,
        "enviar": "",
    }

    if session is None:
        session = requests.Session()

    response = session.post(url_search, headers=headers, data=data, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")
    table = soup.find("table")
    if not table:
        return {"error": "No se encontró la tabla de resultados"}

    results = []

    for row in table.find_all("tr"):
        cells = row.find_all(["td", "th"])
        if len(cells) >= 2:
            domain_name = cells[0].text.strip()
            status = cells[1].text.strip()

            if domain_name == "Nombre de dominio":
                continue

            link_tag = row.find("a")
            result_item = {
                "dominio": domain_name,
                "estado": status,
            }

            if link_tag and "href" in link_tag.attrs:
                href = link_tag["href"]
                if "revisar_contacto.php" in href:
                    detail_url = urljoin("https://nic.bo/", href)
                    detail_data = get_domain_details(session, detail_url)
                    result_item["detalles"] = detail_data

            if len(cells) >= 3:
                result_item["precio"] = cells[2].text.strip()

            results.append(result_item)

    return results


def get_all_subdomains(dominio, session=None):
    """Consulta '.ia.bo' y '.bo' para obtener todos los subdominios posibles sin duplicados."""
    if session is None:
        session = requests.Session()

    data_ia = get_whois_bo(dominio, ".ia.bo", session)
    data_bo = get_whois_bo(dominio, ".bo", session)

    if isinstance(data_ia, dict) and "error" in data_ia:
        data_ia = []
    if isinstance(data_bo, dict) and "error" in data_bo:
        data_bo = []

    all_data = data_ia + data_bo

    seen = set()
    unique_data = []
    for item in all_data:
        if item["dominio"] not in seen:
            seen.add(item["dominio"])
            unique_data.append(item)

    return unique_data


def scan_multiple_domains(dominios):
    """Consulta multiples dominios y extrae todos sus subdominios posibles."""
    all_results = []
    session = requests.Session()

    for dominio in dominios:
        dom_results = get_all_subdomains(dominio, session)
        all_results.extend(dom_results)

    return all_results


def main(argv=None):
    parser = argparse.ArgumentParser(description="Consulta normalizada de dominios en nic.bo")
    parser.add_argument("--target", nargs="+")
    parser.add_argument("--file", help="Archivo con lista de targets")
    args = parser.parse_args(argv)

    targets = get_targets(args)
    if not targets:
        fail("Debes proveer al menos un target (--target o --file)")

    results = []
    session = requests.Session()

    for t in targets:
        dominio_raiz = extract_bo_root(t)
        try:
            dom_results = get_all_subdomains(dominio_raiz, session)
            if not dom_results:
                results.append(
                    {
                        "timestamp": now_iso(),
                        "action": "whois_bo",
                        "target": t,
                        "ok": False,
                        "status": 404,
                        "error": "No se encontraron resultados en nic.bo",
                    }
                )
            else:
                for item in dom_results:
                    payload = {
                        "timestamp": now_iso(),
                        "action": "whois_bo",
                        "target": t,
                        "ok": True,
                        "status": 200,
                        "error": "",
                    }
                    payload.update(normalize_whois_item(item))
                    results.append(payload)
        except Exception as exc:
            results.append(
                {
                    "timestamp": now_iso(),
                    "action": "whois_bo",
                    "target": t,
                    "ok": False,
                    "status": 500,
                    "error": str(exc),
                }
            )

    print_csv(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
