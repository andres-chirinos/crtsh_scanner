---
type: Dataset
title: "Manifiesto de Archivo WARC por Profundidad (warc-crawl)"
description: "Dataset tabular con el manifiesto verificable (ruta, índice CDX, SHA-256, bytes y páginas capturadas) de archivos ISO 28500 .warc.gz generados mediante GNU wget con control de profundidad y cuota."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_crawl.py
tags:
  - warc
  - iso-28500
  - preservacion-web
  - wget
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-warc-crawl
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_crawl.py
    title: "scripts/warc_crawl.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Generación de archivos WARC por profundidad (wget)
      en: Depth-bounded ISO 28500 WARC web crawl (wget)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_crawl.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./warc-crawl.schema.json
      sha256: c7e14b3bbc1dca3520ebc14fa6715478592b07c45f27bee1e9e44dd6f89c5885
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_crawl.py
      engine: python
      job: recon-cli-warc-crawl
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/preservacion-web.md
---

# Generación de Archivos WARC por Profundidad (`warc-crawl`)

Ejecuta GNU `wget --warc-file ... --warc-cdx --recursive --level=<depth> --quota=<quota>m` escribiendo los artefactos `.warc.gz` y `.cdx` en el directorio de salida y emitiendo por `stdout` un manifiesto CSV con `warc_sha256`, `warc_bytes` y `warc_pages_captured`.[^script-warc-crawl]

```bash
recon-cli warc-crawl --quota-mb 25 -- https://example.com 2
```

[^script-warc-crawl]: Implementación en `scripts/warc_crawl.py`.
