---
type: Dataset
title: "Consulta DNS Estructurada (dig)"
description: "Dataset tabular de registros DNS (A, AAAA, CNAME, MX, TXT, NS, SOA, PTR) con TTL, clase y valor parseados desde dig +noall +answer."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dig.py
tags:
  - dns
  - dig
  - red
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-dig
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dig.py
    title: "scripts/dig.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Consulta DNS estructurada (dig)
      en: Structured DNS query (dig)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dig.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./dig.schema.json
      sha256: 385d85d2830f8a6c108da5275203a7abd7a929f5206aac8cb754fe2561dcf448
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dig.py
      engine: python
      job: recon-cli-dig
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
---

# Consulta DNS Estructurada (`dig`)

Invoca `dig +noall +answer` y genera una fila CSV por cada registro encontrado en la sección `ANSWER` (`dig_record_name`, `dig_ttl`, `dig_class`, `dig_type`, `dig_value`).[^script-dig]

## Ejecución (`cli-sandbox`)

```bash
recon-cli dig -- example.com A
```

El contrato de columnas se define en `./dig.schema.json`.

[^script-dig]: Implementación en `scripts/dig.py`.
