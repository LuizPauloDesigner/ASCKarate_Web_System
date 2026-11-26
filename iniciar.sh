#!/usr/bin/env sh
# Linux / macOS: cria o ambiente, instala as dependências e inicia o site.
set -e
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -q -r requirements.txt
echo "Site:   http://127.0.0.1:${PORT:-5000}"
echo "Painel: http://127.0.0.1:${PORT:-5000}/admin"
exec .venv/bin/python app.py
