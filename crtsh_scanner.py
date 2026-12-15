#!/usr/bin/env python3
"""Backward-compatible root CLI shim for `scripts/crtsh_engine.py`.

Preserves legacy invocations such as `.github/workflows/fetch.yml`
(`python crtsh_scanner.py --domain ... --use-db ...`) while keeping the unified
implementation organized under `scripts/crtsh.py` and `scripts/crtsh_engine.py`.
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from crtsh_engine import *  # noqa: F401,F403,E402


if __name__ == "__main__":
    runpy.run_path(str(_SCRIPTS_DIR / "crtsh_engine.py"), run_name="__main__")
