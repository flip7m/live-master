#!/bin/bash

echo "🎬 Starting Live Streamer..."

# Iniciar backend (FastAPI) em background
cd /app/backend
python -m uvicorn main:app --host 0.0.0.0 --port 7201 &

# Servir frontend estático (painel de controle)
cd /app/frontend/dist
python -m http.server 7200 &

# Servir preview da transmissão (1920x1080)
cd /app/frontend/dist
python -m http.server 7205 --directory /app/frontend/dist &

echo "✅ Services started:"
echo "   - Painel: http://localhost:7200"
echo "   - API: http://localhost:7201"
echo "   - Preview (1080p): http://localhost:7205/preview.html"

# Aguardar processos
wait
