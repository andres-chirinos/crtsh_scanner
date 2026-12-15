# Log

## 2026-12-15
- Inicializado el bundle ODKN v0.4 / OKF v0.3 en la raíz de `crtsh_scanner`.
- Unificadas las utilidades de `crt.sh` (`scripts/crtsh.py` + `scripts/crtsh_engine.py`, preservando `crtsh_scanner.py` como shim retrocompatible) bajo `datasets/crtsh` con dos modos: `web` (HTTP) y `db` (PostgreSQL).
- **Ola 1:** Normalización de columnas y raíz `.bo` en `scripts/whois_bo.py`; agregadas 7 utilidades livianas (`tls-audit`, `site-meta`, `tech-detect`, `dns-sec`, `wayback-cdx`, `wayback-save`, `warc-crawl`) con contratos Table Schema, descriptores `cli-sandbox`, políticas Capa 3 y conceptos SKOS (`tecnologia-seguridad-web`, `preservacion-web`).
- **Ola 2:** Agregadas utilidades basadas en Playwright Chromium (`web-snapshot`, `warc-browser`) con `Dockerfile.browser`, contratos Table Schema ISO 28500 WARC/1.1, descriptores `cli-sandbox` y políticas Capa 3.
