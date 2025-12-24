# 🎬 Live Streamer

Sistema local para lives 24/7 no YouTube, rodando em Docker.

## 🚀 Quick Start

### 1. Pré-requisitos
- Docker e Docker Compose instalados
- Stream Key do YouTube (YouTube Studio → Transmitir ao vivo)

### 2. Estrutura de Temas

Organize seus temas na pasta `assets/`:

```
assets/
└── meu-tema/
    ├── musicas/
    │   ├── musica1.mp3
    │   └── musica2.mp3
    └── video/
        └── video-loop.mp4
```

⚠️ **Importante:**
- O vídeo deve ser preparado para loop (fim conecta com início)
- O vídeo deve ser mudo (áudio vem da playlist)
- Músicas em formato MP3

### 3. Iniciar o Sistema

```bash
docker-compose up --build
```

### 4. Acessar

- **Interface:** http://localhost:7200
- **API:** http://localhost:7201/api

## 📖 Uso

1. Acesse `http://localhost:7200`
2. Clique em ⚙️ **Config** e insira sua Stream Key do YouTube
3. Selecione um tema no dropdown
4. Arraste as músicas para ordenar a playlist
5. Clique em **🟢 INICIAR LIVE**

## 🔧 Funcionalidades

- ✅ Detecção automática de temas
- ✅ Playlist ordenável por drag-and-drop
- ✅ Preview do vídeo
- ✅ Troca de tema ao vivo
- ✅ Status em tempo real
- ✅ Persistência de configurações

## 📁 Estrutura do Projeto

```
live/
├── docker-compose.yml
├── Dockerfile
├── backend/          # FastAPI + FFmpeg
├── frontend/         # React + Tailwind
├── assets/           # Seus temas (volume)
└── data/             # SQLite + playlists (volume)
```

## 🔌 Portas

| Serviço | Porta |
|---------|-------|
| Frontend | 7200 |
| Backend API | 7201 |

## 📝 API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/themes` | Lista temas |
| GET | `/api/stream/status` | Status da live |
| POST | `/api/stream/start` | Iniciar live |
| POST | `/api/stream/stop` | Parar live |
| PUT | `/api/settings` | Salvar config |

## 🎥 Requisitos do Vídeo

Para um loop perfeito:
- Resolução: 1280x720 ou 1920x1080
- Codec: H.264
- Sem áudio (ou será ignorado)
- Duração: qualquer (recomendado 1-5 min)

## 🎵 Requisitos das Músicas

- Formato: MP3
- Bitrate: 192-320 kbps (recomendado)
- A ordem é definida via interface

## 📄 Licença

Uso pessoal.
