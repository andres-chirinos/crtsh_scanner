FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RECON_TOOLKIT_ROOT=/app

RUN apt-get update -qq \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends \
       dnsutils \
       iputils-ping \
       traceroute \
       curl \
       wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt pyproject.toml LICENSE README.md /app/
COPY recon_cli.py crtsh_scanner.py /app/
COPY scripts/ /app/scripts/

RUN python3 -m pip install --no-cache-dir --no-input -e . \
    && useradd --create-home --shell /usr/sbin/nologin recon

USER recon

ENTRYPOINT ["recon-cli"]
