---
type: Dataset
title: "Métricas de Popularidad OpenPageRank (open-rank)"
description: "Dataset tabular con puntuación PageRank entera/decimal y ranking global de dominios obtenido desde openpagerank.com."
resource: https://www.domcop.com/openpagerank/
tags:
  - openpagerank
  - reputacion
  - dominios
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-open-rank
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/open_rank.py
    title: "scripts/open_rank.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Métricas OpenPageRank (open-rank)
      en: OpenPageRank domain metrics (open-rank)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/open_rank.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./open-rank.schema.json
      sha256: adffb07b5acedeb5ab338ead4ceb66e0ba99c5a8ad5f9e6579eb5eee3590de6c
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/open_rank.py
      engine: python
      job: recon-cli-open-rank
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/registro-dominios-bo.md
---

# Métricas de Popularidad OpenPageRank (`open-rank`)

Consulta `https://openpagerank.com/api/v1.0/getPageRank` y aplana las métricas devueltas en columnas CSV con prefijo `opr_`.[^script-open-rank]

## Ejecución (`cli-sandbox`) y credenciales

```bash
recon-cli open-rank -- example.com
```

> **Credenciales fuera de banda (`ODKN-E010`):** `scripts/open_rank.py` utiliza la variable de entorno `OPEN_RANK_API_KEY`. Conforme a ODKN v0.3/v0.4, el descriptor `.odkn/access/datasets/open-rank.access.json` **no** declara variables de entorno ni secretos; el operador del runtime consumidor inyecta `OPEN_RANK_API_KEY` localmente vinculada a `binary_id: "recon-cli"`.

El contrato de columnas se define en `./open-rank.schema.json`.

[^script-open-rank]: Implementación en `scripts/open_rank.py`.
