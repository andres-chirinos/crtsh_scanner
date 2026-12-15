---
type: Dataset
title: "Auditoría TLS/SSL en Vivo (tls-audit)"
description: "Dataset tabular con versión TLS, cifrado, validez de cadena X.509, emisor, fechas de expiración y SANs obtenidos directamente del puerto TLS (incluyendo certificados vencidos o autofirmados)."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tls_audit.py
tags:
  - tls
  - ssl
  - seguridad
  - certificados
  - "TLP:CLEAR"
status: stable
sources:
  - id: script-tls-audit
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tls_audit.py
    title: "scripts/tls_audit.py"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Auditoría TLS/SSL en vivo
      en: Live TLS/SSL certificate audit
  metadata:
    - standard: dcat/3.0
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tls_audit.py
      publisher:
        name: Andres Chirinos
        ref: https://github.com/andres-chirinos
      license: MIT
  contracts:
    - standard: tableschema/2.0
      path: ./tls-audit.schema.json
      sha256: b7b66025ed2bb7f5e9c6cadd637f4f9e7a0f383fb30768f1bc48e13311da0aec
      format: csv
  lineage:
    - relation: prov:wasGeneratedBy
      ref: https://github.com/andres-chirinos/crtsh_scanner/blob/master/scripts/tls_audit.py
      engine: python
      job: recon-cli-tls-audit
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:broader
      path: /concepts/tecnologia-seguridad-web.md
    - predicate: skos:related
      path: /datasets/crtsh.md
---

# Auditoría TLS/SSL en Vivo (`tls-audit`)

Inspecciona el handshake TLS activo en puerto 443 y parsea el certificado X.509 en formato DER incluso cuando está expirado o es autofirmado.[^script-tls-audit]

```bash
recon-cli tls-audit -- example.com
```

[^script-tls-audit]: Implementación en `scripts/tls_audit.py`.
