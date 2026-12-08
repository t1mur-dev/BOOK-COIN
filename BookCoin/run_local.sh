#!/usr/bin/env bash
# Run BookCoin locally (PC + phone on the same Wi-Fi). Usage: ./run_local.sh [port]
set -e
cd "$(dirname "$0")"
PORT="${1:-8000}"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r backend/requirements.txt
if [ ! -f .env ]; then cp .env.example .env; sed -i.bak 's#^DATABASE_URL=.*#DATABASE_URL=sqlite:///./bookcoin.db#' .env && rm -f .env.bak; fi
echo ""
echo "BookCoin ishga tushmoqda..."
echo "  Shu kompyuterda:   http://localhost:${PORT}/app/"
LAN_IP=$(python3 -c "import socket; s=socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('8.8.8.8',80)); print(s.getsockname()[0]); s.close()" 2>/dev/null || true)
if [ -n "$LAN_IP" ]; then echo "  Telefondan (Wi-Fi): http://${LAN_IP}:${PORT}/app/"; fi
echo "  API hujjatlari:     http://localhost:${PORT}/docs"
echo "  To‘xtatish: Ctrl+C"
echo ""
exec .venv/bin/uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port "$PORT"
