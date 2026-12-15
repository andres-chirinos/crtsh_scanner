---
type: Dataset
title: "Sonda ICMP y Latencia RTT (ping)"
description: "Dataset tabular de conectividad ICMP con estadísticas de latencia RTT (min, avg, max, mdev en milisegundos)."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ping.py
tags:
  - ping
  - icmp
  - latencia
  - red
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-ping
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ping.py
    title: "scripts/ping.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Sonda de conectividad ICMP (ping)
      en: ICMP reachability and RTT probe (ping)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ping.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./ping.schema.json
      sha256: ee78d1d099479e2596e9144b5f9f9b584edd31a5fa63ade23f4140a6d8b738f9
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ping.py
      engine: python
      job: recon-cli-ping
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
---

# Sonda ICMP y Latencia RTT (`ping`)

Ejecuta `ping -c <count>` sobre un host o IP y extrae las métricas `ping_min`, `ping_avg`, `ping_max` y `ping_mdev` en milisegundos.[^script-ping]

## Ejecución (`cli-sandbox`)

```bash
recon-cli ping --count 4 -- example.com
```

El contrato de columnas se define en `./ping.schema.json`.

[^script-ping]: Implementación en `scripts/ping.py`.
