#!/usr/bin/env bash
# Installiert Smart Classroom als systemd-Dienst: startet automatisch nach dem Booten.
# Aufruf (als normaler Benutzer, NICHT mit sudo):  bash scripts/install_service.sh
set -euo pipefail

if [[ "$EUID" -eq 0 ]]; then
  echo "Bitte ohne sudo ausführen – das Skript ruft sudo selbst auf." >&2
  exit 1
fi

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"

if [[ ! -x "$APP_DIR/.venv/bin/smart-classroom" ]]; then
  echo "Bitte zuerst 'uv sync --extra hardware' ausführen." >&2
  exit 1
fi
if [[ ! -f "$APP_DIR/.env" ]]; then
  echo "Hinweis: Keine .env gefunden – es werden die Standardwerte aus dem Code genutzt." >&2
fi

sed -e "s|__USER__|$USER|g" -e "s|__APP_DIR__|$APP_DIR|g" \
  "$APP_DIR/deploy/smart-classroom.service" \
  | sudo tee /etc/systemd/system/smart-classroom.service > /dev/null

sudo systemctl daemon-reload
sudo systemctl enable --now smart-classroom
systemctl --no-pager status smart-classroom --lines=5 || true
echo "Fertig. Dashboard: http://$(hostname).local:8000 (oder die IP des Pi)"
