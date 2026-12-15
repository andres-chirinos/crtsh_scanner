---
type: Dataset
title: "Cobertura Histórica en Wayback Machine (wayback-cdx)"
description: "Dataset tabular de solo lectura consultando la CDX API de Internet Archive: total de capturas, primera/última fecha archivada, códigos HTTP 200 y enlace a la captura más reciente."
resource: https://web.archive.org/
tags:
  - wayback
  - cdx
  - preservacion-web
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-wayback-cdx
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_cdx.py
    title: "scripts/wayback_cdx.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Cobertura histórica Wayback Machine (CDX)
      en: Wayback Machine CDX historical coverage
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_cdx.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./wayback-cdx.schema.json
      sha256: 1a77c1b58bd29dbe3d786870a3c93f78c4bc156e3e9b168a1d65860d1833c648
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_cdx.py
      engine: python
      job: recon-cli-wayback-cdx
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/preservacion-web.md
---

# Cobertura Histórica en Wayback Machine (`wayback-cdx`)

Consulta `https://web.archive.org/cdx/search/cdx` en modo solo lectura para medir la historia preservada de un dominio o URL.[^script-wayback-cdx]

```bash
recon-cli wayback-cdx --match-type host -- example.com
```

[^script-wayback-cdx]: Implementación en `scripts/wayback_cdx.py`.
