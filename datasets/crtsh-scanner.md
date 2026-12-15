---
type: Dataset
title: "Escáner Histórico y Análisis Temporal crt.sh (crtsh-scanner)"
description: "Dataset de análisis temporal de subdominios (CSV) y registros crudos de certificados X.509 (JSONL) producidos por crtsh_scanner.py vía HTTP o PostgreSQL."
resource: https://crt.sh/
tags:
  - crtsh
  - certificate-transparency
  - analisis-temporal
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-crtsh-scanner
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/crtsh_scanner.py
    title: "crtsh_scanner.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Análisis temporal de certificados crt.sh
      en: crt.sh temporal certificate analysis
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/crtsh_scanner.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./crtsh-scanner.schema.json
      sha256: 218abd80b411771c8c43814737c94c3cc3a8a287e704f76d08571296add47051
      format: csv
    - standard: jsonschema/2020-12
      path: ./crtsh-scanner-jsonl.schema.json
      sha256: 1f1f9a779a841847fd88de9ef9173a8a7f02df31a5038002cc703d1588a9ea19
      format: jsonl
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/crtsh_scanner.py
      engine: python
      job: recon-cli-crtsh-scanner
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/transparencia-certificados.md
    - predicate: skos:related
      path: /datasets/crtsh.md
---

# Escáner Histórico y Análisis Temporal `crt.sh` (`crtsh-scanner`)

Expone las dos salidas estructuradas principales de `crtsh_scanner.py`[^script-crtsh-scanner] redirigiendo logs de progreso a `stderr` y entregando datos limpios por `stdout`:

1. **Análisis temporal CSV (`./crtsh-scanner.schema.json`):** `domain, level, first_seen, last_seen, is_active`.
2. **Certificados crudos JSONL (`./crtsh-scanner-jsonl.schema.json`):** una línea JSON por certificado X.509.

## Ejecución (`cli-sandbox`)

```bash
recon-cli crtsh-scanner --output-format analysis-csv --exclude-expired -- example.com
recon-cli crtsh-scanner --output-format jsonl --exclude-expired -- example.com
```

[^script-crtsh-scanner]: Implementación completa en `crtsh_scanner.py`.
