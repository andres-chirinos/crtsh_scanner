# Datasets

Salidas tabulares (`csv`) y estructuradas (`jsonl`) generadas bajo demanda mediante el entrypoint `recon-cli` (Capa 2 `cli-sandbox`).

* [Registro WHOIS NIC.BO (`whois-bo`)](whois-bo.md) - Dominios y titularidad bajo `.bo` desde `nic.bo` (`TLP:GREEN`).
* [Subdominios `crt.sh` (`crtsh`)](crtsh.md) - Subdominios únicos extraídos de logs de Certificate Transparency.
* [Escáner Histórico `crt.sh` (`crtsh-scanner`)](crtsh-scanner.md) - Análisis temporal de vigencia y registros crudos JSONL vía HTTP o PostgreSQL.
* [Consulta DNS Estructurada (`dig`)](dig.md) - Registros DNS parseados (`name`, `ttl`, `class`, `type`, `value`).
* [Consulta DNS Compacta (`dnslookup`)](dnslookup.md) - Resolución rápida vía `dig +short` o `nslookup`.
* [Sonda ICMP (`ping`)](ping.md) - Métricas de latencia RTT (`min`, `avg`, `max`, `mdev`).
* [Trazado de Ruta (`traceroute`)](traceroute.md) - Saltos de red intermedios vía `traceroute` / `tracepath`.
* [Sonda HTTP/HTTPS (`curl`)](curl.md) - Código HTTP final y latencia total (`time_total`).
* [Enriquecimiento IP/ASN (`ipguide`)](ipguide.md) - Bloque CIDR, ASN, organización y geolocalización vía `ip.guide`.
* [Métricas OpenPageRank (`open-rank`)](open-rank.md) - PageRank y ranking global vía `openpagerank.com`.
