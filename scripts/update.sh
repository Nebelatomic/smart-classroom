#!/usr/bin/env bash
# Wartung: Code von GitHub holen, Abhängigkeiten aktualisieren, Dienst neu starten.
set -euo pipefail
cd "$(dirname "$0")/.."

git pull --ff-only
uv sync --extra hardware
sudo systemctl restart smart-classroom
systemctl --no-pager status smart-classroom --lines=5 || true
