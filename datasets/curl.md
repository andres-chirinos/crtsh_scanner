---
type: Dataset
title: "Sonda HTTP/HTTPS y Latencia (curl)"
description: "Dataset tabular de disponibilidad web con código de estado HTTP final y latencia total medidos con curl."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/curl.py
tags:
  - curl
  - http
  - disponibilidad
  - red
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-curl
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/curl.py
    title: "scripts/curl.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Sonda HTTP/HTTPS (curl)
      en: HTTP/HTTPS availability probe (curl)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/curl.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./curl.schema.json
      sha256: 9ef444864cb97d2fd939ec771d84bb52d0b57ec287d06e6245b613902e77c970
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/curl.py
      engine: python
      job: recon-cli-curl
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
---

# Sonda HTTP/HTTPS y Latencia (`curl`)

Realiza una solicitud HTTP/HTTPS siguiendo redirecciones (`-L --max-time 15`) y registra `curl_http_code` y `curl_latency_seconds` sin volcar el cuerpo HTML.[^script-curl]

## Ejecución (`cli-sandbox`)

```bash
recon-cli curl -- https://example.com
```

El contrato de columnas se define en `./curl.schema.json`.

[^script-curl]: Implementación en `scripts/curl.py`.
