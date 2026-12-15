---
type: Dataset
title: "Subdominios vía crt.sh (crtsh)"
description: "Dataset tabular de subdominios únicos extraídos de Subject Alternative Names (SAN) mediante la API JSON pública de crt.sh."
resource: https://crt.sh/
tags:
  - crtsh
  - certificate-transparency
  - subdominios
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-crtsh
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
    title: "scripts/crtsh.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Enumeración de subdominios crt.sh
      en: crt.sh subdomain enumeration
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./crtsh.schema.json
      sha256: 62d133062fb9d6e50fd3aedbe1f31cc91521a0405cc18eff156028c709a4bce5
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/crtsh.py
      engine: python
      job: recon-cli-crtsh
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/transparencia-certificados.md
---

# Subdominios vía `crt.sh` (`crtsh`)

Consulta `https://crt.sh/?q=%.<dominio>&output=json` y emite una fila CSV por cada subdominio único normalizado en `crt_subdomain`.[^script-crtsh]

## Ejecución (`cli-sandbox`)

```bash
recon-cli crtsh -- umsa.bo
```

El contrato tabular reside en `./crtsh.schema.json`. Para análisis histórico de fechas de vigencia o consulta directa por PostgreSQL, ver [crtsh-scanner](crtsh-scanner.md).

[^script-crtsh]: Implementación en `scripts/crtsh.py`.
