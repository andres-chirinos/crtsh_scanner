---
type: Concept
title: "Transparencia de Certificados (Certificate Transparency)"
description: "Enumeración pasiva de dominios y subdominios a partir de logs públicos de certificados X.509 indexados por crt.sh."
resource: https://crt.sh/
tags:
  - certificate-transparency
  - tls
  - subdominios
  - "TLP:CLEAR"
status: stable
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Transparencia de certificados
      en: Certificate Transparency
    alt_label:
      es: [Logs CT, Enumeración SSL/TLS]
      en: [CT logs, Subdomain enumeration]
  relations:
    - predicate: skos:related
      ref: wikidata:Q19892172
---

# Transparencia de Certificados (Certificate Transparency)

Concepto base para las herramientas que consultan certificados SSL/TLS públicos emitidos para un dominio o palabra clave y extraen sus Subject Alternative Names (SAN):

* [Subdominios vía `crt.sh` HTTP (`crtsh`)](../datasets/crtsh.md)
* [Escáner Histórico y Análisis Temporal `crt.sh` (`crtsh-scanner`)](../datasets/crtsh-scanner.md)
