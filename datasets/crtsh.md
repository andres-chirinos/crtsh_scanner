---
type: Dataset
title: "Subdominios y Certificados crt.sh (web y PostgreSQL)"
description: "Dataset unificado de subdominios únicos, análisis temporal de vigencia y registros crudos de certificados X.509 desde crt.sh en dos modos de acceso: API HTTP (web) o conexión directa a PostgreSQL (db)."
resource: https://crt.sh/
tags:
  - crtsh
  - certificate-transparency
  - subdominios
  - postgresql
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-crtsh
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
    title: "scripts/crtsh.py"
  - id: script-crtsh-engine
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh_engine.py
    title: "scripts/crtsh_engine.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:55:00Z"
x-odkn:
  labels:
    pref_label:
      es: Enumeración y análisis de certificados crt.sh (web / db)
      en: crt.sh certificate and subdomain discovery (web / db)
    alt_label:
      es: [crt.sh HTTP, crt.sh PostgreSQL, Certificate Transparency]
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./crtsh.schema.json
      sha256: 49fff0dddda6d076dd4979fb351392f6e92301cec73adf6c31a01df5dc66238c
      format: csv
    - standard: tableschema/2.0
      path: ./crtsh-analysis.schema.json
      sha256: 218abd80b411771c8c43814737c94c3cc3a8a287e704f76d08571296add47051
      format: csv
    - standard: jsonschema/2020-12
      path: ./crtsh-jsonl.schema.json
      sha256: b1800e8cf37b4e83d12b3de70d7e06bc4c2e8afda27710b8a1e68d150ce692af
      format: jsonl
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
      engine: python
      job: recon-cli-crtsh
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/transparencia-certificados.md
---

# Subdominios y Certificados `crt.sh` (Modos `web` y `db`)

Unifica la consulta sobre Certificate Transparency de `crt.sh`[^script-crtsh] usando el motor compartido[^script-crtsh-engine] con **dos modos de acceso**:

1. **Modo `web` (`--source web`):** Consulta la API HTTP JSON pública `https://crt.sh/?output=json&...` (rápido para dominios puntuales, soporta `--exclude-expired`).
2. **Modo `db` (`--source db`):** Se conecta directamente a la base PostgreSQL pública de `crt.sh` (`crt.sh:5432`, base `certwatch`, usuario `guest`), ideal para volúmenes grandes, filtros de niveles (`--levels`) y consultas con límite configurable (`--db-limit`).

## Formatos de salida y contratos

* **CSV estándar del toolkit (`./crtsh.schema.json`):** `timestamp, action, target, ok, status, error, crt_source, crt_subdomain`.
* **CSV de análisis temporal (`./crtsh-analysis.schema.json`):** `domain, level, first_seen, last_seen, is_active`.
* **JSONL de certificados crudos (`./crtsh-jsonl.schema.json`):** un objeto JSON por certificado X.509.

## Ejecución (`cli-sandbox`)

```bash
# Modo web (HTTP API)
recon-cli crtsh --source web --output-format csv -- umsa.bo
recon-cli crtsh --source web --output-format analysis-csv --exclude-expired -- umsa.bo
recon-cli crtsh --source web --output-format jsonl --exclude-expired -- umsa.bo

# Modo db (PostgreSQL directo)
recon-cli crtsh --source db --output-format csv -- umsa.bo
recon-cli crtsh --source db --output-format analysis-csv -- umsa.bo
recon-cli crtsh --source db --output-format jsonl -- umsa.bo
```

[^script-crtsh]: Interfaz unificada en `scripts/crtsh.py`.
[^script-crtsh-engine]: Motor HTTP y PostgreSQL compartido en `scripts/crtsh_engine.py`.
