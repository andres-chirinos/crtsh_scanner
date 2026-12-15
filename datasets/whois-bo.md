---
type: Dataset
title: "Registro WHOIS NIC.BO (whois-bo)"
description: "Dataset tabular generado por scraping de nic.bo con dominios .bo registrados, estado, precios y detalles de titularidad/contacto."
resource: https://www.nic.bo/
tags:
  - whois
  - bolivia
  - nic-bo
  - "TLP:GREEN"
status: stable
sources:
  - id: script-whois-bo
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/whois_bo.py
    title: "scripts/whois_bo.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Registro WHOIS NIC.BO
      en: NIC.BO WHOIS registry lookup
    alt_label:
      es: [WHOIS Bolivia, Dominios .bo]
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/whois_bo.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./whois-bo.schema.json
      sha256: 93ea5ec8f3d5096bbd96dc358a49dbc2033fd886ef3d30a706eb9af710e1f86f
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/whois_bo.py
      engine: python
      job: recon-cli-whois-bo
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/registro-dominios-bo.md
    - predicate: dct:spatial
      ref: wikidata:Q750
---

# Registro WHOIS NIC.BO (`whois-bo`)

Produce una fila CSV por cada dominio o subdominio `.bo` descubierto en `nic.bo` para la raíz consultada.[^script-whois-bo]

## Ejecución (`cli-sandbox`)

```bash
recon-cli whois-bo -- umsa
```

El contrato de columnas base y prefijadas `whois_*` vive en `./whois-bo.schema.json`. Debido a que las respuestas de `nic.bo` pueden incluir nombres de titulares y datos de contacto, este dataset lleva clasificación `TLP:GREEN` y `has_personal_data: true` en `.odkn/policy/datasets/whois-bo.policy.json`.

[^script-whois-bo]: Implementación del adaptador en `scripts/whois_bo.py`.
