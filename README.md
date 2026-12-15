# crtsh_scanner
A tool to discover domains using crt.sh site.

# Install
```console
pip install -r requirements.txt
pip install psycopg2-binary publicsuffixlist  # Recommended for --use-db and domain parsing
```

# Usage
```console
usage: crtsh_scanner.py [-h] (--domain N [N ...] | --keyword K [K ...])
                        [--extended] [--exclude_expired] [--uncached]
                        [--csv FILE] [--use-db] [--db-limit DB_LIMIT]
                        [--levels LEVELS]

Discover domains using crt.sh.

optional arguments:
  -h, --help            show this help message and exit
  --domain N [N ...], -d N [N ...]
                        crt.sh domain query. Specify multiple using --domain <domain>
  --keyword K [K ...], -k K [K ...]
                        crt.sh keyword query (e.g., 'bolivia'). Specify multiple using --keyword <keyword>
  --extended            include wildcard searches with domain private suffix
                        ('google.%.%' for 'google.com').
  --exclude_expired     Exclude expired certificates.
  --uncached            Only return domains not previously discovered (not in PEM cache).
  --csv FILE            Save discovered domains to CSV (e.g. --csv domains.csv).
  --use-db              Query the crt.sh PostgreSQL database directly instead of the HTTP API.
  --db-limit DB_LIMIT   Maximum number of records to retrieve when using --use-db.
  --levels LEVELS       Extra subdomain levels to allow when querying by domain (e.g. 1, 2).
  --jsonl FILE          Save raw certificate data to file as JSON Lines (JSONL).
  --analyze-csv FILE    Save subdomain analysis (first seen, last seen, status, level) to CSV.
  --state-dir DIR       Directory to save state (seen certs cache). Default: state
```

# Example
Discover domains from SSL certificate SAN (Subject Alternate Name) field.
```console
$ python crtsh_scanner.py -d example.com
Domain: ['example.com'], Extended: False, Exclude Expired: False, Uncached: False
https://crt.sh/?output=json&Identity=example.com
New domains found: 8.  Total: 8
New domains found: 2.  Total: 10
New domains found: 1.  Total: 11
New domains found: 1.  Total: 12
New domains found: 3.  Total: 15
{'*.test1.com', 'www.example.net', 'support.example.com', 'example.net', 'm.example.com', 'm.testexample.com',
'dev.example.com', 'example.org', 'example.edu', 'example.com', 'www.example.com', '*.example.com', 'www.example.org',
'products.example.com', 'www.example.edu'}
```

Exclude expired certificates in domain discovery.
```console
$ python crtsh_scanner.py -d example.com --exclude_expired
Domain: ['example.com'], Extended: False, Exclude Expired: True, Uncached: False
https://crt.sh/?output=json&exclude=expired&Identity=example.com
New domains found: 8.  Total: 8
{'www.example.com', 'example.net', 'example.edu', 'example.com', 'www.example.net', 'www.example.org', 'example.org', 'www.example.edu'}
```

Discover only previous unseen domains.  This is useful when the script is run on an on-going basis and set to alert for new domains.
```console
$ python crtsh_scanner.py -d example.com --uncached
Domain: ['example.com'], Extended: False, Exclude Expired: False, Uncached: True
https://crt.sh/?output=json&Identity=example.com
New domains found: 4.  Total: 4
{'m.testexample.com', '*.test1.com', 'example.com', 'www.example.com'}
```

Include crt.sh wildcard searches in domain discovery.  Depending on how domain name, this could result in a large number of results.
```console
$ python crtsh_scanner.py -d crizal.com --extended
Domain: ['crizal.com'], Keyword: None, Extended: True, Levels: None, Exclude Expired: False, Uncached: False, Use DB: False
https://crt.sh/?output=json&Identity=crizal.com
New domains found: 45.  Total: 45
https://crt.sh/?output=json&q=crizal.%25.%25
New domains found: 2.  Total: 2
New domains found: 2.  Total: 4
New domains found: 2.  Total: 6
New domains found: 2.  Total: 8
{'crizal.com.br', 'www.essilorpro.nl', 'www.essilorpro.no', 'www.essilorpro.fi', 'www.admin.eservices.essilor.com', 'www.essilorpro.dk', 'admin.eservices.bbgr.com', 'admin.eservices.essilor.com', 'bbgr.med-cis.com', 'www.essilor.hu', 'www.essilor.rs', 'www.essilor.cz', 'www.essilor.de', 'www.varilux.com.tr', 'www.crizal.com.br', 'www.bbgr.es', 'www.essilor.bg', 'tracking.essilor.ch', 'www.crizal.de', 'crizal.com.ar', 'crizal.com', 'www.essilor.co.il', 'admin.valoptec.com', 'www.essilor.ch', 'www.essilorpro.se', 'www.xperio.es', 'crizal.co.za', 'www.essilorpro.es', 'www.crizal.es', 'www.essilor.si', 'www.crizal.co.za', 'essilor.ca', 'www.optifog.de', 'eyestation.bbgr.com', 'www.crizal.com.tr', 'www.valoptec.com', 'www.essilor.med-cis.com', 'www.essilor.pl', 'www.xperio.de', 'www.essilorpro.co.uk', 'www.eyezen.de', 'www.essilor.hr', 'www.essilorpro.de', 'www.essilor.ro', 'www.crizal.com', 'essilor.med-cis.com', 'crizal.com.tr', 'www.essilor.sk', 'www.essilorpro.be', 'www.essilorpro.pt', 'www.essilor.ca', '*.crizal.com.ar'}
```

Discover domains using a keyword in the crt.sh PostgreSQL database, limiting output levels.
```console
$ python crtsh_scanner.py -d example.com --levels 1 --use-db --db-limit 1000
Domain: ['example.com'], Keyword: None, Extended: False, Levels: 1, Exclude Expired: False, Uncached: False, Use DB: True
--- [DB Query Attempt 1/5] querying example.com ---
New domains found via DB: 3. Total: 3
{'example.com', 'www.example.com', 'test.example.com'}
```

Perform a subdomain analysis, exporting raw JSONL and analysis files.
```console
$ python crtsh_scanner.py -d example.com --analyze-csv analysis.csv --jsonl certificates.jsonl
Domain: ['example.com'], Keyword: None, ...
JSONL saved to: certificates.jsonl (15 cert records)
Analysis CSV saved to: analysis.csv (10 domains)
```
The analysis CSV will contain: `domain, level, first_seen, last_seen, is_active`, allowing you to see exactly when a domain appeared, when it disappeared, and if it's currently valid (Vigente/Expirado).

# ODKN v0.4 Bundle & `recon-cli`

Este repositorio también se expone como un **bundle nativo [ODKN v0.4 / OKF v0.3](https://github.com/andres-chirinos/odkn)** en la raíz:

- **Capa 1 (Semántica y Contratos):** [`index.md`](index.md), [`concepts/`](concepts/index.md), [`datasets/`](datasets/index.md) (18 utilidades CLI con contratos locales `tableschema/2.0` / `jsonschema/2020-12` anclados por `sha256`, incluyendo Ola 1 liviana y Ola 2 con Playwright Chromium) y [`computations/pipeline-recon.md`](computations/pipeline-recon.md) (linaje declarativo PROV-O).
- **Capa 2 (Acceso `cli-sandbox`):** [`.odkn/access/datasets/`](.odkn/access/datasets/) expone cada utilidad a través del entrypoint unificado `recon-cli` cumpliendo `ODKN-E010` (`--` antes de placeholders tipados y sin secretos en el descriptor). En `datasets/crtsh` se exponen explícitamente ambos modos: `--source web` (HTTP API) y `--source db` (PostgreSQL directo).
- **Capa 3 (Gobernanza Declarativa):** [`.odkn/policy/`](.odkn/policy/) declara pistas `authoritative: false` y guardrails TLP 2.0 (`TLP:GREEN` + `has_personal_data: true` + `allow_external_llm_context: false` en `datasets/whois-bo` y `computations/pipeline-recon`; `TLP:CLEAR` en el resto).

## Instalar y ejecutar `recon-cli`
```console
pip install -e .               # Core + Ola 1 (liviano)
pip install -e ".[browser]"    # + Ola 2 (Playwright Chromium; o usar Dockerfile.browser)
recon-cli dig -- example.com A
recon-cli crtsh --source web --output-format csv -- umsa.bo
recon-cli crtsh --source db --output-format analysis-csv -- umsa.bo
recon-cli tls-audit -- umsa.bo
recon-cli tech-detect -- https://umsa.bo
recon-cli site-meta -- https://umsa.bo
recon-cli dns-sec -- umsa.bo
recon-cli wayback-cdx --match-type host -- umsa.bo
recon-cli wayback-save -- https://umsa.bo
recon-cli warc-crawl --quota-mb 25 -- https://umsa.bo 2
recon-cli web-snapshot -- https://umsa.bo
recon-cli warc-browser --max-pages 10 -- https://umsa.bo 1
```

Para `datasets/open-rank` (`OPEN_RANK_API_KEY`) y opcionalmente `datasets/wayback-save` (`IA_ACCESS_KEY`, `IA_SECRET_KEY`), las credenciales se inyectan fuera de banda por el operador (nunca se declaran en `.odkn/access/`).

## Validar el bundle ODKN offline
```console
pip install pytest "git+https://github.com/andres-chirinos/odkn.git#subdirectory=usecases/odkn/python"
odkn validate . --strict --json
odkn verify . --all --min-trust discovery --no-default-trust-config --json
pytest -v
```

## Promover a `execution_mode: "oci-ro"`
Tras publicar la imagen definida en [`Dockerfile`](Dockerfile) mediante `.github/workflows/publish-oci.yml`, actualiza los descriptores con el digest real de GHCR:
```console
python3 scripts/update_oci_digest.py --digest sha256:<64-hex-chars> --mode add
```

