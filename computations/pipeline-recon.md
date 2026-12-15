---
type: Pipeline
title: "Pipeline de Reconocimiento de Dominios (pipeline_recon)"
description: "Flujo orquestado en tres etapas que parte de un dominio raíz en NIC.BO, enumera subdominios vía crt.sh y ejecuta sondas de red, DNS, IP/ASN y OpenPageRank en paralelo."
resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/.github/workflows/pipeline_recon.yml
tags:
  - pipeline
  - reconocimiento
  - bolivia
  - "TLP:GREEN"
status: stable
sources:
  - id: workflow-recon
    resource: https://github.com/andres-chirinos/crtsh_scanner/blob/master/.github/workflows/pipeline_recon.yml
    title: "GitHub Actions Workflow: Recon Pipeline"
generated:
  by: antigravity/odkn-v0.4
  at: "2026-12-15T18:45:00Z"
x-odkn:
  labels:
    pref_label:
      es: Pipeline de reconocimiento de dominios
      en: Domain reconnaissance pipeline
  lineage:
    - relation: prov:used
      path: /datasets/whois-bo.md
      engine: python
      job: stage-1-whois-bo
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/crtsh.md
      engine: python
      job: stage-2-crtsh
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/dnslookup.md
      engine: python
      job: stage-3-dnslookup
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/dig.md
      engine: python
      job: stage-3-dig
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/ping.md
      engine: python
      job: stage-3-ping
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/curl.md
      engine: python
      job: stage-3-curl
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/ipguide.md
      engine: python
      job: stage-3-ipguide
      repository: https://github.com/andres-chirinos/crtsh_scanner
    - relation: prov:used
      path: /datasets/open-rank.md
      engine: python
      job: stage-3-open-rank
      repository: https://github.com/andres-chirinos/crtsh_scanner
  relations:
    - predicate: skos:related
      path: /concepts/registro-dominios-bo.md
    - predicate: skos:related
      path: /concepts/transparencia-certificados.md
    - predicate: skos:related
      path: /concepts/reconocimiento-dns.md
---

# Pipeline de Reconocimiento de Dominios

Orquestación implementada en `.github/workflows/pipeline_recon.yml`[^workflow-recon]:

1. **Etapa 1 — Descubrimiento registral `.bo`:** Ejecuta [WHOIS NIC.BO](../datasets/whois-bo.md) sobre el término objetivo y extrae los dominios registrados (`whois_dominio`).
2. **Etapa 2 — Enumeración de subdominios CT:** Ejecuta [crt.sh](../datasets/crtsh.md) sobre los dominios descubiertos (o el objetivo inicial si no hubo coincidencias) para obtener subdominios únicos (`crt_subdomain`).
3. **Etapa 3 — Enriquecimiento en paralelo:** Ejecuta simultáneamente [dnslookup](../datasets/dnslookup.md), [dig](../datasets/dig.md), [ping](../datasets/ping.md), [curl](../datasets/curl.md), [ipguide](../datasets/ipguide.md) y [open-rank](../datasets/open-rank.md) sobre la lista consolidada de subdominios.

> Este pipeline hereda la clasificación `TLP:GREEN` al consumir datos de titularidad de [whois-bo](../datasets/whois-bo.md).

[^workflow-recon]: Definición declarativa del workflow en `.github/workflows/pipeline_recon.yml`.
