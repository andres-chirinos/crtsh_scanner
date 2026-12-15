---
type: Dataset
title: "Auditoría de Higiene DNS y Correo (dns-sec)"
description: "Dataset tabular de postura de seguridad DNS y correo electrónico (SPF, DMARC y su política, CAA, DNSSEC, MX y NS) consultado vía dnspython."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dns_sec.py
tags:
  - dns
  - dnssec
  - spf
  - dmarc
  - seguridad
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-dns-sec
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dns_sec.py
    title: "scripts/dns_sec.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Higiene DNS y correo (SPF, DMARC, CAA, DNSSEC)
      en: DNS and email security hygiene (SPF, DMARC, CAA, DNSSEC)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dns_sec.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./dns-sec.schema.json
      sha256: 7014bd98b0e267883f7aa8e15f3d795decfcdb9118d0cad1c5474395709b8283
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/dns_sec.py
      engine: python
      job: recon-cli-dns-sec
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/tecnologia-seguridad-web.md
    - predicate: skos:related
      path: /datasets/dig.md
---

# Auditoría de Higiene DNS y Correo (`dns-sec`)

Verifica registros `TXT` (`v=spf1`), `_dmarc.<dominio>` (`v=DMARC1` + política `p=`), `CAA`, `DNSKEY`/`DS` (DNSSEC), `MX` y `NS` mediante `dnspython`.[^script-dns-sec]

```bash
recon-cli dns-sec -- example.com
```

[^script-dns-sec]: Implementación en `scripts/dns_sec.py`.
