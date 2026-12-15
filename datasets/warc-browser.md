---
type: Dataset
title: "Archivo WARC Renderizado con Navegador (warc-browser)"
description: "Dataset tabular con el manifiesto verificable (ruta, índice CDX, SHA-256, páginas y recursos) de archivos ISO 28500 WARC/1.1 .warc.gz capturados tras ejecutar JavaScript con Playwright."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_browser.py
tags:
  - warc
  - iso-28500
  - playwright
  - spa
  - preservacion-web
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-warc-browser
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_browser.py
    title: "scripts/warc_browser.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:35:00Z"
x-odkn:
  labels:
    pref_label:
      es: Archivado WARC renderizado con navegador (Playwright)
      en: Browser-rendered ISO 28500 WARC/1.1 archiving (Playwright)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_browser.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./warc-browser.schema.json
      sha256: dab3de0ed1131830c00fba6c343b3a6b363b121268f1289850e743fdd44a8cee
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/warc_browser.py
      engine: python
      job: recon-cli-warc-browser
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/preservacion-web.md
    - predicate: skos:related
      path: /datasets/warc-crawl.md
---

# Archivo WARC Renderizado con Navegador (`warc-browser`)

Complementa [warc-crawl](warc-crawl.md) para sitios modernos (React, Angular, Vue, portales gubernamentales SPA) interceptando todas las respuestas HTTP/HTTPS en Playwright Chromium y empaquetándolas en un archivo estándar ISO 28500 WARC/1.1 `.warc.gz` + índice `.cdx`.[^script-warc-browser]

```bash
recon-cli warc-browser --max-pages 10 -- https://example.com 1
```

[^script-warc-browser]: Implementación en `scripts/warc_browser.py`.
