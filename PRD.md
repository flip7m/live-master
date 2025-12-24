# [PRD] Live-Streamer Local (Docker Edition)

## 1. Visão Geral

| Campo | Valor |
|-------|-------|
| **Data** | 24/12/2025 |
| **Autor** | Felipe |
| **Status** | ✅ Pronto para Execução |
| **Objetivo** | Uso pessoal — sistema local para lives 24/7 no YouTube |

---

## 2. O Problema

Manter o OBS aberto 24h consome recursos e interface gráfica. Quero uma solução **simples, local e dockerizada** que me permita:

- ✅ Transmitir vídeos em loop + playlist de música para o YouTube
- ✅ Gerenciar tudo por uma interface web clean e funcional
- ✅ Trocar de "tema" (vídeo + playlist) ao vivo quando quiser
- ✅ Sem complexidade — apenas o necessário para funcionar

---

## 3. Conceito Central: TEMA

> **TEMA = Vídeo de Fundo + Playlist de Músicas**

Os temas são **detectados automaticamente** pela estrutura de pastas. Não é necessário "criar" tema via interface — basta criar a pasta corretamente.

### Tema Existente

| Tema | Vídeo | Músicas |
|------|-------|---------|
| 🎤 Rap | `rap/video/rap-loop.mp4` | `rap/musicas/` (5 músicas) |

### Regras do Sistema

| Regra | Descrição |
|-------|-----------|
| **Detecção Automática** | O sistema escaneia `assets/` e detecta temas automaticamente |
| **Vídeo sem Áudio** | O vídeo é mudo — o som vem 100% da playlist |
| **Loop Seamless** | O vídeo já vem preparado (fim conecta com início) |
| **Formato Músicas** | Arquivos `.mp3` |
| **Formato Vídeo** | Arquivo `.mp4` (1 por tema) |
| **Troca ao Vivo** | Pode trocar de tema durante a transmissão |

### Como Criar Novo Tema

1. Criar pasta `assets/{nome-do-tema}/`
2. Criar subpasta `musicas/` e colocar os arquivos `.mp3`
3. Criar subpasta `video/` e colocar o arquivo `.mp4`
4. Reiniciar o sistema ou clicar em "Recarregar Temas" na interface
5. O novo tema aparece automaticamente

---

## 4. Arquitetura Técnica

### Stack

| Camada | Tecnologia | Descrição |
|--------|------------|-----------|
| **Frontend** | React + Tailwind CSS | Interface web responsiva |
| **Backend** | Python FastAPI | API REST + gerenciamento FFmpeg |
| **Persistência** | SQLite | Banco local (ordem das playlists, config RTMP) |
| **Streaming** | FFmpeg | Encoding e transmissão RTMP |
| **Infraestrutura** | Docker Compose | Container único com tudo |

### Portas

| Serviço | Porta | URL |
|---------|-------|-----|
| **Frontend** | 7200 | `http://localhost:7200` |
| **Backend API** | 7201 | `http://localhost:7201/api` |

### Volumes Docker

| Volume | Caminho Container | Descrição |
|--------|-------------------|-----------|
| `./assets` | `/app/assets` | Temas (vídeos + músicas) |
| `./data` | `/app/data` | SQLite + configurações |

### Estrutura de Pastas

```
assets/
└── {nome-do-tema}/           # Cada pasta = 1 Tema
    ├── musicas/              # Músicas do tema (.mp3)
    │   └── *.mp3
    └── video/                # Vídeo do tema (.mp4)
        └── *.mp4             # Apenas 1 vídeo por tema
```

**Exemplo real (Tema: Rap):**

```
assets/
└── rap/
    ├── musicas/
    │   ├── Chuva e Polvora.mp3
    │   ├── Desabafo 1.mp3
    │   ├── Força e Vivência 4.mp3
    │   ├── Parabéns pra quê_.mp3
    │   └── Planto semente na terra rachada,.mp3
    └── video/
        └── rap-loop.mp4
```

---

## 5. Funcionalidades

### 5.1 Dashboard (Tela Única Principal)

Tudo em uma única tela: preview do vídeo, playlist ordenável, e controles de transmissão.

| Funcionalidade | Descrição |
|----------------|-----------|
| **Seletor de Tema** | Dropdown para escolher/trocar tema |
| **Preview Vídeo** | Visualização do vídeo do tema selecionado |
| **Playlist Ordenável** | Drag-and-drop para definir ordem das músicas |
| **Status da Live** | 🔴 Offline / 🟡 Conectando / 🟢 Ao Vivo |
| **Música Atual** | Nome da música em reprodução |
| **Uptime** | Tempo de transmissão |
| **Iniciar/Parar** | Botões de controle da transmissão |
| **Salvar Ordem** | Persiste a ordem da playlist |
| **Recarregar Temas** | Força nova varredura da pasta `assets/` |

### 5.2 Configurações (Modal ou Tela Secundária)

| Funcionalidade | Descrição |
|----------------|-----------|
| **URL RTMP** | Servidor RTMP (ex: `rtmp://a.rtmp.youtube.com/live2`) |
| **Stream Key** | Chave de transmissão do YouTube |
| **Qualidade** | 720p (leve) ou 1080p (mais pesado) |
| **Salvar** | Persiste configurações no SQLite |

### 5.3 Comportamento da Playlist

| Comportamento | Descrição |
|---------------|-----------|
| **Ordem** | Toca na ordem definida pelo usuário (drag-and-drop) |
| **Loop** | Quando termina a última música, volta para a primeira |
| **Independência** | Playlist roda independente do loop do vídeo |

---

## 6. Interface do Usuário

> **Simplificação:** Apenas **2 telas** — Dashboard (tudo junto) + Configurações

### Tela 1: Dashboard (Tela Principal Unificada)

```
┌────────────────────────────────────────────────────────────────────────────┐
│  🎬 Live Streamer                                              ⚙️ Config  │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                            │
│  ┌─────────────────────────────────┐  ┌─────────────────────────────────┐ │
│  │                                 │  │  Tema: [🎤 Rap ▼] [🔄 Reload]  │ │
│  │                                 │  ├─────────────────────────────────┤ │
│  │       [PREVIEW DO VÍDEO]        │  │                                 │ │
│  │         rap-loop.mp4            │  │  📋 Playlist (arraste p/ ordenar)│ │
│  │                                 │  │  ┌─────────────────────────────┐│ │
│  │                                 │  │  │ ≡ ▶ Chuva e Polvora.mp3    ││ │
│  └─────────────────────────────────┘  │  │ ≡   Desabafo 1.mp3          ││ │
│                                       │  │ ≡   Força e Vivência 4.mp3  ││ │
│  ┌─────────────────────────────────┐  │  │ ≡   Parabéns pra quê_.mp3   ││ │
│  │  Status: 🟢 Ao Vivo             │  │  │ ≡   Planto semente na...    ││ │
│  │  Música: Chuva e Polvora.mp3    │  │  └─────────────────────────────┘│ │
│  │  Uptime: 02:34:15               │  │                                 │ │
│  └─────────────────────────────────┘  │  [� Salvar Ordem]              │ │
│                                       └─────────────────────────────────┘ │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │        [ 🟢 INICIAR LIVE ]              [ � PARAR LIVE ]           │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                            │
│  💡 Para criar novo tema: crie pasta em assets/ → {tema}/musicas + video  │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

**Elementos:**
- **Esquerda:** Preview do vídeo + Status + Controles
- **Direita:** Seletor de tema + Playlist com drag-and-drop
- **Rodapé:** Dica de como criar novo tema

### Tela 2: Configurações (Modal)

```
┌─────────────────────────────────────────────────────────┐
│  ⚙️ Configurações de Stream                    [✕]     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   URL RTMP:                                            │
│   [rtmp://a.rtmp.youtube.com/live2_______________]     │
│                                                         │
│   Stream Key:                                          │
│   [xxxx-xxxx-xxxx-xxxx_________________________] 👁️   │
│                                                         │
│   Qualidade:                                           │
│   ● 720p 30fps (Recomendado - leve para CPU)           │
│   ○ 1080p 30fps (Requer mais processamento)            │
│                                                         │
│   [💾 Salvar Configurações]                            │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Resumo das Telas

| Tela | Tipo | Conteúdo |
|------|------|----------|
| **Dashboard** | Página principal | Preview + Playlist + Controles |
| **Configurações** | Modal | RTMP URL + Stream Key + Qualidade |

---

## 7. Fluxo Técnico do FFmpeg

### Diagrama

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Vídeo (.mp4)   │────▶│                 │     │                 │
│  -stream_loop   │     │     FFmpeg      │────▶│    YouTube      │
│                 │     │     Encoder     │     │    (RTMP)       │
└─────────────────┘     │                 │     │                 │
                        │  - libx264      │     └─────────────────┘
┌─────────────────┐     │  - aac audio    │
│  Playlist       │────▶│  - flv output   │
│  (concat .mp3)  │     │                 │
└─────────────────┘     └─────────────────┘
```

### Comando FFmpeg (Referência)

```bash
ffmpeg \
  -stream_loop -1 -re -i "/app/assets/rap/video/rap-loop.mp4" \
  -f concat -safe 0 -stream_loop -1 -i "/app/data/playlist_rap.txt" \
  -map 0:v -map 1:a \
  -c:v libx264 -preset veryfast -b:v 3000k -maxrate 3000k -bufsize 6000k \
  -c:a aac -b:a 192k -ar 44100 \
  -f flv "rtmp://a.rtmp.youtube.com/live2/STREAM_KEY"
```

### Arquivo playlist.txt

O FFmpeg usa arquivo `.txt` para concatenar músicas:

```
file '/app/assets/rap/musicas/Chuva e Polvora.mp3'
file '/app/assets/rap/musicas/Desabafo 1.mp3'
file '/app/assets/rap/musicas/Força e Vivência 4.mp3'
file '/app/assets/rap/musicas/Parabéns pra quê_.mp3'
file '/app/assets/rap/musicas/Planto semente na terra rachada,.mp3'
```

---

## 8. Troca de Tema ao Vivo

### Estratégia Escolhida: Restart Rápido

Para simplicidade, a troca de tema será feita por **restart do processo FFmpeg**:

1. Usuário clica em "Trocar Tema"
2. Backend envia `SIGTERM` para FFmpeg atual
3. Backend inicia novo FFmpeg com novo tema
4. **Tempo de interrupção:** ~2-3 segundos

> **Nota:** Implementação de transição suave (crossfade) é possível mas adiciona complexidade. Para uso pessoal, o restart rápido é suficiente.

---

## 9. API Backend

### Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/api/themes` | Lista todos os temas detectados |
| `GET` | `/api/themes/{id}` | Detalhes de um tema (músicas, vídeo) |
| `PUT` | `/api/themes/{id}/order` | Salva ordem da playlist |
| `POST` | `/api/themes/reload` | Força recarregamento dos temas |
| `GET` | `/api/stream/status` | Status da transmissão |
| `POST` | `/api/stream/start` | Inicia transmissão |
| `POST` | `/api/stream/stop` | Para transmissão |
| `POST` | `/api/stream/switch/{theme_id}` | Troca tema ao vivo |
| `GET` | `/api/settings` | Obtém configurações RTMP |
| `PUT` | `/api/settings` | Salva configurações RTMP |

### Modelos SQLite

```sql
-- Configurações gerais
CREATE TABLE settings (
    id INTEGER PRIMARY KEY,
    rtmp_url TEXT NOT NULL,
    stream_key TEXT NOT NULL,
    quality TEXT DEFAULT '720p'
);

-- Ordem das playlists (por tema)
CREATE TABLE playlist_order (
    id INTEGER PRIMARY KEY,
    theme_name TEXT NOT NULL,
    track_order TEXT NOT NULL  -- JSON array com ordem das músicas
);
```

---

## 10. Estrutura do Projeto

```
live/
├── PRD.md                   # Este documento
├── docker-compose.yml       # Orquestração Docker
├── Dockerfile               # Build do container
│
├── backend/
│   ├── main.py              # FastAPI app + rotas
│   ├── ffmpeg_manager.py    # Gerenciador do processo FFmpeg
│   ├── theme_scanner.py     # Varredura de temas em assets/
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # Conexão SQLite
│   └── requirements.txt     # Dependências Python
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Componente raiz
│   │   ├── Dashboard.jsx        # Tela principal (tudo junto)
│   │   ├── components/
│   │   │   ├── StatusBadge.jsx
│   │   │   ├── VideoPreview.jsx
│   │   │   ├── PlaylistEditor.jsx  # Drag-and-drop
│   │   │   └── SettingsModal.jsx   # Modal de config
│   │   └── api.js               # Chamadas ao backend
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── assets/                  # [VOLUME] Seus temas
│   └── rap/
│       ├── musicas/
│       │   └── *.mp3
│       └── video/
│           └── rap-loop.mp4
│
└── data/                    # [VOLUME] Persistência
    ├── config.db            # SQLite
    └── playlist_*.txt       # Gerado dinamicamente
```

---

## 11. Docker Compose

```yaml
version: '3.8'

services:
  livestreamer:
    build: .
    container_name: livestreamer
    ports:
      - "7200:7200"  # Frontend
      - "7201:7201"  # Backend API
    volumes:
      - ./assets:/app/assets:ro    # Temas (somente leitura)
      - ./data:/app/data           # Persistência
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
```

---

## 12. Requisitos Não-Funcionais

| Requisito | Especificação |
|-----------|---------------|
| **Latência UI** | Resposta < 200ms para ações |
| **Troca de Tema** | Transição em < 3 segundos |
| **Persistência** | Configurações persistem após restart |
| **Encoding** | x264 preset `veryfast` (otimizado para CPU) |
| **Bitrate Vídeo** | 3000 Kbps para 720p / 4500 Kbps para 1080p |
| **Bitrate Áudio** | 192 Kbps AAC |

---

## 13. Checklist de Implementação

### Fase 1: Infraestrutura ⚙️
- [ ] Criar `Dockerfile` com Python + FFmpeg + Node
- [ ] Criar `docker-compose.yml` com volumes e portas
- [ ] Setup inicial FastAPI com SQLite
- [ ] Estrutura de pastas do projeto

### Fase 2: Backend 🐍
- [ ] `theme_scanner.py` - Detectar temas automaticamente
- [ ] `ffmpeg_manager.py` - Start/Stop/Switch FFmpeg
- [ ] `models.py` + `database.py` - SQLite models
- [ ] `main.py` - Todas as rotas da API
- [ ] Geração dinâmica do `playlist.txt`

### Fase 3: Frontend ⚛️
- [ ] Setup Vite + React + Tailwind
- [ ] `Dashboard.jsx` - Tela única (preview + playlist + controles)
- [ ] `VideoPreview.jsx` - Player de preview do vídeo
- [ ] `PlaylistEditor.jsx` - Drag-and-drop para ordenar músicas
- [ ] `StatusBadge.jsx` - Indicador de status (Offline/Ao Vivo)
- [ ] `SettingsModal.jsx` - Modal de configuração RTMP
- [ ] `api.js` - Integração com backend

### Fase 4: Integração e Testes 🧪
- [ ] Teste transmissão real para YouTube
- [ ] Teste troca de tema ao vivo
- [ ] Teste persistência após restart
- [ ] Ajustes finos de bitrate/qualidade

---

## 14. Próximos Passos

1. **Iniciar implementação** seguindo checklist da Fase 1
2. **Testar localmente** com Docker Compose
3. **Primeira transmissão** com tema Rap
4. **Iterar** conforme necessidade

---

**✅ PRD Finalizado e Pronto para Execução!**

| Portas | URL |
|--------|-----|
| Frontend | `http://localhost:7200` |
| Backend API | `http://localhost:7201/api` |