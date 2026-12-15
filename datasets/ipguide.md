---
type: Dataset
title: "Enriquecimiento IP, CIDR y ASN (ipguide)"
description: "Dataset tabular de red, bloque CIDR, sistema autónomo (ASN), organización y geolocalización obtenido desde ip.guide."
resource: https://ip.guide/
tags:
  - ip
  - asn
  - cidr
  - geolocalizacion
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-ipguide
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ipguide.py
    title: "scripts/ipguide.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Enriquecimiento IP/ASN (ip.guide)
      en: IP/CIDR/ASN enrichment (ip.guide)
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ipguide.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./ipguide.schema.json
      sha256: 1ced1c51b4f0e42141e50fa585df61af6a14ae30038eb2de32d6dc35faa8fea7
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/ipguide.py
      engine: python
      job: recon-cli-ipguide
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/reconocimiento-dns.md
---

# Enriquecimiento IP, CIDR y ASN (`ipguide`)

Consulta `https://ip.guide/<target>` (IP, CIDR o ASN) y aplana la respuesta JSON en columnas CSV con prefijo `ipg_`.[^script-ipguide]

## Ejecución (`cli-sandbox`)

```bash
recon-cli ipguide -- 1.1.1.1
```

El contrato de columnas se define en `./ipguide.schema.json`.

[^script-ipguide]: Implementación en `scripts/ipguide.py`.
