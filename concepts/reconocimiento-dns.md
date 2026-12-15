---
type: Concept
title: "Reconocimiento DNS y Conectividad de Red"
description: "Dominio conceptual que agrupa utilidades de resolución DNS, pruebas ICMP, trazado de rutas, sondeo HTTP y enriquecimiento IP/ASN."
resource: https://github.com/andres-chirinos/crtsh_scanner
tags:
  - dns
  - red
  - reconocimiento
  - "TLP:CLEAR"
status: stable
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Reconocimiento DNS y conectividad de red
      en: DNS reconnaissance and network probing
    alt_label:
      es: [Sondeo DNS, Diagnóstico de red]
      en: [DNS lookup, Network diagnostics]
  relations:
    - predicate: skos:related
      ref: wikidata:Q8767
---

# Reconocimiento DNS y Conectividad de Red

Agrupa las sondas técnicas de infraestructura que operan sobre hosts, direcciones IP, bloques CIDR, sistemas autónomos (ASN) y endpoints HTTP/HTTPS:

* [Consulta DNS Estructurada (`dig`)](../datasets/dig.md)
* [Consulta DNS Compacta (`dnslookup`)](../datasets/dnslookup.md)
* [Sonda ICMP (`ping`)](../datasets/ping.md)
* [Trazado de Ruta (`traceroute`)](../datasets/traceroute.md)
* [Sonda HTTP/HTTPS (`curl`)](../datasets/curl.md)
* [Enriquecimiento IP/ASN (`ipguide`)](../datasets/ipguide.md)
