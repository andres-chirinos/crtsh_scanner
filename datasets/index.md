# Datasets

Salidas tabulares (`csv`) y estructuradas (`jsonl`) generadas bajo demanda mediante el entrypoint `recon-cli` (Capa 2 `cli-sandbox`).

### Descubrimiento y Red
* [Registro WHOIS NIC.BO (`whois-bo`)](whois-bo.md) - Dominios, DNS y titularidad normalizados bajo `.bo` desde `nic.bo` (`TLP:GREEN`).
* [Subdominios y Certificados `crt.sh` (`crtsh`)](crtsh.md) - Descubrimiento de subdominios, análisis temporal y JSONL de certificados en dos modos: `web` (HTTP) y `db` (PostgreSQL).
* [Consulta DNS Estructurada (`dig`)](dig.md) - Registros DNS parseados (`name`, `ttl`, `class`, `type`, `value`).
* [Consulta DNS Compacta (`dnslookup`)](dnslookup.md) - Resolución rápida vía `dig +short` o `nslookup`.
* [Sonda ICMP (`ping`)](ping.md) - Métricas de latencia RTT (`min`, `avg`, `max`, `mdev`).
* [Trazado de Ruta (`traceroute`)](traceroute.md) - Saltos de red intermedios vía `traceroute` / `tracepath`.
* [Sonda HTTP/HTTPS (`curl`)](curl.md) - Código HTTP final y latencia total (`time_total`).
* [Enriquecimiento IP/ASN (`ipguide`)](ipguide.md) - Bloque CIDR, ASN, organización y geolocalización vía `ip.guide`.
* [Métricas OpenPageRank (`open-rank`)](open-rank.md) - PageRank y ranking global vía `openpagerank.com`.

### Tecnología, Seguridad y Metadatos Web (Ola 1)
* [Auditoría TLS/SSL en Vivo (`tls-audit`)](tls-audit.md) - Versión TLS, emisor, expiración, SANs y validez (incluyendo vencidos/autofirmados).
* [Metadatos Web y Grafo de Enlaces (`site-meta`)](site-meta.md) - Título, idioma, cabeceras de seguridad, `robots.txt`/`sitemap.xml`/`security.txt` y dominios externos enlazados.
* [Detección de Tecnologías (`tech-detect`)](tech-detect.md) - Fingerprinting estilo Wappalyzer (CMS, frameworks, servidores, CDNs, analítica).
* [Higiene DNS y Correo (`dns-sec`)](dns-sec.md) - Auditoría `SPF`, `DMARC`, `CAA`, `DNSSEC`, `MX` y `NS`.

### Preservación Web y Archivado (Ola 1)
* [Cobertura Histórica Wayback CDX (`wayback-cdx`)](wayback-cdx.md) - Historial de capturas en Internet Archive (solo lectura).
* [Archivado Wayback Save Page Now (`wayback-save`)](wayback-save.md) - Envío de URLs a `web.archive.org/save/`.
* [Rastreo WARC por Profundidad (`warc-crawl`)](warc-crawl.md) - Generación de `.warc.gz` + `.cdx` ISO 28500 con GNU `wget` y manifiesto CSV con `sha256`.

### Renderizado con Navegador / SPA (Ola 2 — `Dockerfile.browser`)
* [Captura Visual y Terceros (`web-snapshot`)](web-snapshot.md) - Captura PNG renderizada, título post-JS y lista de dominios de terceros vía Playwright Chromium.
* [Archivo WARC con Navegador (`warc-browser`)](warc-browser.md) - Captura WARC/1.1 ISO 28500 `.warc.gz` + `.cdx` de sitios JS/SPA con control de profundidad y límite de páginas.
