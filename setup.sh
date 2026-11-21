#!/usr/bin/env bash
# One-time setup: PostgreSQL 16, Python 3.12, Odoo 18 Community source, virtualenv, odoo.conf.
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(pwd)"

if [[ "$(uname)" == "Darwin" ]]; then
  command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
  brew list postgresql@16 >/dev/null 2>&1 || brew install postgresql@16
  brew list python@3.12  >/dev/null 2>&1 || brew install python@3.12
  brew services start postgresql@16 >/dev/null
  PY=/opt/homebrew/opt/python@3.12/bin/python3.12
  export PATH="/opt/homebrew/opt/postgresql@16/bin:$PATH"
else
  PY=$(command -v python3.12 || command -v python3)
fi

if [[ ! -d odoo ]]; then
  echo "Downloading Odoo 18 Community..."
  git clone --depth 1 -b 18.0 https://github.com/odoo/odoo.git odoo
fi

if [[ ! -d .venv ]]; then
  "$PY" -m venv .venv
fi
.venv/bin/pip install -q --upgrade pip wheel setuptools
.venv/bin/pip install -q -r odoo/requirements.txt

if [[ ! -f odoo.conf ]]; then
  sed "s#__ROOT__#${ROOT}#g" odoo.conf.example > odoo.conf
  echo "Created odoo.conf"
fi
echo "Setup complete. Next: ./reinstall.sh && ./start.sh"
