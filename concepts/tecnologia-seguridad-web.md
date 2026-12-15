---
type: Concept
title: "Tecnología, Metadatos y Seguridad Web"
description: "Fingerprinting tecnológico estilo Wappalyzer, inspección TLS en vivo, metadatos HTML/grafo de enlaces e higiene DNS/correo (SPF, DMARC, CAA, DNSSEC)."
resource: https://github.com/andres-chirinos/crtsh_scanner
tags:
  - seguridad-web
  - fingerprinting
  - tls
  - dnssec
  - "TLP:CLEAR"
status: stable
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T19:30:00Z"
x-odkn:
  labels:
    pref_label:
      es: Tecnología, metadatos y seguridad web
      en: Web technology, metadata, and security posture
    alt_label:
      es: [Wappalyzer, Auditoría TLS, Higiene DNS]
  relations:
    - predicate: skos:related
      path: /concepts/reconocimiento-dns.md
---

# Tecnología, Metadatos y Seguridad Web

Reúne sondas de postura técnica y stack web utilizadas para caracterizar sitios bolivianos:

* [Auditoría TLS en Vivo (`tls-audit`)](../datasets/tls-audit.md)
* [Metadatos, Cabeceras y Grafo de Enlaces (`site-meta`)](../datasets/site-meta.md)
* [Detección de Tecnologías (`tech-detect`)](../datasets/tech-detect.md)
* [Higiene DNS y Correo (`dns-sec`)](../datasets/dns-sec.md)
* [Captura Visual y Terceros (`web-snapshot`)](../datasets/web-snapshot.md)
