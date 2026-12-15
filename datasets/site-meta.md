---
type: Dataset
title: "Metadatos Web, Cabeceras de Seguridad y Grafo de Enlaces (site-meta)"
description: "Dataset tabular con título, idioma, cabeceras HTTP de seguridad (HSTS, CSP, XFO, XCTO), archivos estándar (robots.txt, sitemap.xml, security.txt), feeds RSS y dominios externos enlazados."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/site_meta.py
tags:
  - http
  - metadatos
  - enlaces
  - seguridad-web
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-site-meta
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/site_meta.py
    title: "scripts/site_meta.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Metadatos web y grafo de enlaces
      en: Web metadata and hyperlink graph
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/site_meta.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./site-meta.schema.json
      sha256: 76aeef6936fa9f1d7b48df13804de687997ce546413637ca8835d9e3bc592b31
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/site_meta.py
      engine: python
      job: recon-cli-site-meta
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/tecnologia-seguridad-web.md
---

# Metadatos Web, Cabeceras y Grafo de Enlaces (`site-meta`)

Extrae información de portada (`title`, `description`, `html_lang`, `server`), cabeceras de endurecimiento HTTP, presencia de `robots.txt`/`sitemap.xml`/`security.txt` y dominios externos enlazados.[^script-site-meta]

```bash
recon-cli site-meta -- https://example.com
```

[^script-site-meta]: Implementación en `scripts/site_meta.py`.
