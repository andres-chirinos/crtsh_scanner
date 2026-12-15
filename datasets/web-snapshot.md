---
type: Dataset
title: "Captura Visual Renderizada y Terceros (web-snapshot)"
description: "Dataset tabular generado con Chromium headless (Playwright) con captura PNG (ruta y SHA-256), título post-JS, errores de consola y lista de dominios de terceros cargados."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/web_snapshot.py
tags:
  - playwright
  - screenshot
  - terceros
  - soberania-digital
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-web-snapshot
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/web_snapshot.py
    title: "scripts/web_snapshot.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:35:00Z"
x-odkn:
  labels:
    pref_label:
      es: Captura visual y auditoría de terceros (Playwright)
      en: Rendered web snapshot and third-party dependency audit
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/web_snapshot.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./web-snapshot.schema.json
      sha256: 9d3b902fbdd0ce14670519c3fe2dc07129f57e4a0d61c8f59de97d80810d9d71
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/web_snapshot.py
      engine: python
      job: recon-cli-web-snapshot
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/tecnologia-seguridad-web.md
    - predicate: skos:related
      path: /datasets/site-meta.md
---

# Captura Visual Renderizada y Terceros (`web-snapshot`)

Renderiza páginas SPA/JS con Playwright Chromium (`Dockerfile.browser`), guarda la captura PNG en `--out-dir` y emite por `stdout` un manifiesto CSV con `snap_screenshot_sha256`, `snap_third_party_count` y `snap_third_party_domains`.[^script-web-snapshot]

```bash
recon-cli web-snapshot -- https://example.com
```

[^script-web-snapshot]: Implementación en `scripts/web_snapshot.py`.
