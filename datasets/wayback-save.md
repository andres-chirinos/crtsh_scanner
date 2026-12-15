---
type: Dataset
title: "Archivado en Wayback Machine Save Page Now (wayback-save)"
description: "Dataset tabular de recibos de archivado generados al enviar URLs al servicio Save Page Now (SPN) de Internet Archive."
resource: https://web.archive.org/save/
tags:
  - wayback
  - archivado
  - preservacion-web
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-wayback-save
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_save.py
    title: "scripts/wayback_save.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Archivado Wayback Machine (Save Page Now)
      en: Wayback Machine Save Page Now submission
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_save.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./wayback-save.schema.json
      sha256: aa998111a6d5530c6d2720b75a6e4a5f2c68b899b4a7631630b7bd0b91a1c32e
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/wayback_save.py
      engine: python
      job: recon-cli-wayback-save
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/preservacion-web.md
    - predicate: skos:related
      path: /datasets/wayback-cdx.md
---

# Archivado en Wayback Machine (`wayback-save`)

Envía URLs públicas a `https://web.archive.org/save/` y devuelve el recibo con `wb_job_id` y `wb_archived_url`.[^script-wayback-save]

> **Credenciales opcionales fuera de banda (`ODKN-E010`):** Para mayor cuota en SPN2, el operador puede inyectar `IA_ACCESS_KEY` e `IA_SECRET_KEY` en el entorno del ejecutor (`binary_id: "recon-cli"`), nunca en `.odkn/access/`.

```bash
recon-cli wayback-save -- https://example.com
```

[^script-wayback-save]: Implementación en `scripts/wayback_save.py`.
