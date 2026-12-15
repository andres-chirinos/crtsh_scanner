---
type: Dataset
title: "Consulta DNS Compacta (dnslookup)"
description: "Dataset tabular de resolución DNS rápida mediante dig +short (con respaldo automático a nslookup)."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dnslookup.py
tags:
  - dns
  - dnslookup
  - red
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-dnslookup
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dnslookup.py
    title: "scripts/dnslookup.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Consulta DNS compacta (dnslookup)
      en: Compact DNS lookup (dnslookup)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dnslookup.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./dnslookup.schema.json
      sha256: 6a9ce6ba67b0b0ab0c30d051be501d451fa7ba9bcc6adae294bc81015f5c3bfd
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dnslookup.py
      engine: python
      job: recon-cli-dnslookup
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
    - predicate: skos:related
      path: /datasets/dig.md
---

# Consulta DNS Compacta (`dnslookup`)

Emite una fila CSV por objetivo con la salida compacta en `raw_output` utilizando `dig +short` o `nslookup` como respaldo.[^script-dnslookup]

## Ejecución (`cli-sandbox`)

```bash
recon-cli dnslookup -- example.com A
```

El contrato de columnas se define en `./dnslookup.schema.json`.

[^script-dnslookup]: Implementación en `scripts/dnslookup.py`.
