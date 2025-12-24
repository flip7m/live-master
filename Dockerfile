# ============================================
# Live Streamer - Dockerfile
# Python + FFmpeg + Node + Chromium (para captura de tela)
# ============================================

FROM python:3.11-slim

# Instalar FFmpeg, Chromium, Xvfb e dependências
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    chromium \
    xvfb \
    xauth \
    xdotool \
    unclutter \
    && rm -rf /var/lib/apt/lists/*

# Instalar Node.js para build do frontend
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Diretório de trabalho
WORKDIR /app

# ============================================
# Backend - Python dependencies
# ============================================
COPY backend/requirements.txt /app/backend/
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# Copiar código backend
COPY backend/ /app/backend/

# ============================================
# Frontend - Build React app
# ============================================
COPY frontend/package*.json /app/frontend/
WORKDIR /app/frontend
RUN npm install

COPY frontend/ /app/frontend/
RUN npm run build

# ============================================
# Preparar para execução
# ============================================
WORKDIR /app

# Criar pasta de dados se não existir
RUN mkdir -p /app/data

# Copiar script de inicialização
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Expor portas
EXPOSE 7200 7201 7205

# Iniciar
CMD ["/app/entrypoint.sh"]
