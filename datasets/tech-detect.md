---
type: Dataset
title: "Detección de Tecnologías Web (tech-detect)"
description: "Dataset tabular de tecnologías web detectadas estilo Wappalyzer (CMS, frameworks, servidores, CDNs, analítica) a partir de cabeceras, cookies, meta tags, scripts y HTML."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tech_detect.py
tags:
  - wappalyzer
  - fingerprinting
  - tecnologias-web
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-tech-detect
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tech_detect.py
    title: "scripts/tech_detect.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Detección de tecnologías web (estilo Wappalyzer)
      en: Web technology fingerprinting (Wappalyzer-style)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tech_detect.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./tech-detect.schema.json
      sha256: 2736c859eb16a137137253929949afd2869b16daa5dd4f41cda738693660d6f1
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tech_detect.py
      engine: python
      job: recon-cli-tech-detect
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/tecnologia-seguridad-web.md
---

# Detección de Tecnologías Web (`tech-detect`)

Identifica CMS (WordPress, Joomla, Drupal, Moodle, OJS, CKAN), frameworks, servidores web, CDNs y analítica usando el catálogo local `scripts/data/tech_signatures.json`.[^script-tech-detect] Emite una fila CSV por cada tecnología detectada.

```bash
recon-cli tech-detect -- https://example.com
```

[^script-tech-detect]: Implementación en `scripts/tech_detect.py`.
