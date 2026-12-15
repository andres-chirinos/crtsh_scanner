---
okf_version: "0.3"
title: "Toolkit de Reconocimiento de Dominios y Red (crtsh_scanner)"
description: "Catálogo ODKN v0.4 de utilidades CLI de descubrimiento de dominios, transparencia de certificados, DNS, WHOIS NIC.BO, conectividad de red y reputación."
license: MIT
x-odkn:
  base_uri: https://github.com/andres-chirinos/crtsh_scanner/odkn/
  tlp_ceiling: "TLP:GREEN"
  prefixes:
    recon: https://github.com/andres-chirinos/crtsh_scanner/odkn/
    dcat: http://www.w3.org/ns/dcat#
    dct: http://purl.org/dc/terms/
    prov: http://www.w3.org/ns/prov#
    skos: http://www.w3.org/2004/02/skos/core#
    wikidata: https://www.wikidata.org/wiki/
---

# Toolkit de Reconocimiento de Dominios y Red (`crtsh_scanner`)

Bundle **OKF v0.3 / ODKN v0.4** que expone las utilidades CLI del repositorio [crtsh_scanner](https://github.com/andres-chirinos/crtsh_scanner) mediante descriptores reproducibles `cli-sandbox` (`recon-cli`), contratos tabulares Table Schema / JSON Schema verificados por SHA-256 y pistas declarativas de gobernanza.

* [Conceptos](concepts/index.md) - Taxonomía SKOS de dominios, DNS y transparencia de certificados.
* [Datasets](datasets/index.md) - Salidas tabulares y JSONL producidas por cada utilidad CLI (`recon-cli`).
* [Cómputos y Pipelines](computations/index.md) - Orquestación declarativa del flujo de reconocimiento multi-etapa.
