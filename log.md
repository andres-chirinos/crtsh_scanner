# Log

## 2026-12-15
- Inicializado el bundle ODKN v0.4 / OKF v0.3 en la raíz de `crtsh_scanner`.
- Unificadas las utilidades de `crt.sh` (`scripts/crtsh.py` + `scripts/crtsh_engine.py`, preservando `crtsh_scanner.py` como shim retrocompatible) bajo un único concepto `datasets/crtsh` con dos modos de acceso: `web` (HTTP) y `db` (PostgreSQL).
- Modeladas las 9 utilidades CLI como conceptos `Dataset` bajo `datasets/` con contratos `tableschema/2.0` y `jsonschema/2020-12`, descriptores Capa 2 (`cli-sandbox` con `recon-cli`) y pistas Capa 3 (`.odkn/policy/`).
- Agregado el concepto `computations/pipeline-recon` con linaje declarativo PROV-O sobre el flujo `whois-bo -> crtsh -> {dnslookup, dig, ping, curl, ipguide, open-rank}`.
