#!/usr/bin/env bash
set -euo pipefail
export SIC_RELEASE="${CF_PAGES_COMMIT_SHA:-$(git rev-parse HEAD)}"
python3 -m venv /tmp/sic-cloudflare-build
PY=/tmp/sic-cloudflare-build/bin/python
"$PY" -m pip install Pillow==11.3.0
"$PY" scripts/build.py
"$PY" scripts/validate.py
"$PY" scripts/optimize-production.py
node --check assets/js/app.js
node --check assets/js/island-hero-slider-v1.js
