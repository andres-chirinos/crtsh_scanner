---
type: Dataset
title: "Trazado de Ruta de Red (traceroute)"
description: "Dataset tabular con los saltos intermedios de red y tiempos de respuesta obtenidos mediante traceroute o tracepath."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/traceroute.py
tags:
  - traceroute
  - red
  - enrutamiento
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-traceroute
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/traceroute.py
    title: "scripts/traceroute.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Trazado de ruta de red (traceroute)
      en: Network path trace (traceroute)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/traceroute.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./traceroute.schema.json
      sha256: afd7a1f59d6ebc9ea1223555138426680e00e3cbe8c72d2b060e8398e15df721
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/traceroute.py
      engine: python
      job: recon-cli-traceroute
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
---

# Trazado de Ruta de Red (`traceroute`)

Ejecuta `traceroute -m <max_hops>` (con respaldo automático a `tracepath`) y devuelve la traza completa en `raw_output`.[^script-traceroute]

## Ejecución (`cli-sandbox`)

```bash
recon-cli traceroute --max-hops 20 -- example.com
```

El contrato de columnas se define en `./traceroute.schema.json`.

[^script-traceroute]: Implementación en `scripts/traceroute.py`.
