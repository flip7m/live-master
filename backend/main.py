"""
Live Streamer - Backend API
FastAPI application for managing 24/7 YouTube streams
"""
import os
import json
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db, init_db, engine
from models import Base, Settings, PlaylistOrder
from theme_scanner import ThemeScanner, Theme
from ffmpeg_manager import ffmpeg_manager

# ============================================
# Inicialização
# ============================================

app = FastAPI(
    title="Live Streamer API",
    description="API para gerenciar streaming 24/7 no YouTube",
    version="1.0.0"
)

# CORS - permitir frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Criar tabelas no startup
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    # Garantir que existe um registro de settings
    db = next(get_db())
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)
        db.commit()
    db.close()


# Scanner de temas
scanner = ThemeScanner()


# ============================================
# Schemas Pydantic
# ============================================

class ThemeResponse(BaseModel):
    name: str
    video_path: str
    video_filename: str
    music_folder: str
    tracks: List[str]
    track_count: int

    class Config:
        from_attributes = True


class PlaylistOrderRequest(BaseModel):
    tracks: List[str]


class SettingsRequest(BaseModel):
    rtmp_url: str
    stream_key: str
    quality: str = "720p"


class SettingsResponse(BaseModel):
    rtmp_url: str
    stream_key: str
    quality: str

    class Config:
        from_attributes = True


class StreamStatusResponse(BaseModel):
    is_live: bool
    status: str
    theme_name: Optional[str]
    current_track: Optional[str]
    uptime: Optional[str]
    error_message: Optional[str]


class StartStreamRequest(BaseModel):
    theme_name: str


# ============================================
# Rotas: Temas
# ============================================

@app.get("/api/themes", response_model=List[ThemeResponse])
def list_themes(db: Session = Depends(get_db)):
    """Lista todos os temas detectados"""
    themes = scanner.scan_themes()
    
    # Aplicar ordem personalizada se existir
    result = []
    for theme in themes:
        # Verificar se existe ordem personalizada
        order = db.query(PlaylistOrder).filter(
            PlaylistOrder.theme_name == theme.name
        ).first()
        
        if order:
            try:
                custom_order = json.loads(order.track_order)
                # Reordenar tracks
                ordered_tracks = []
                for track in custom_order:
                    if track in theme.tracks:
                        ordered_tracks.append(track)
                # Adicionar tracks que não estão na ordem (novos arquivos)
                for track in theme.tracks:
                    if track not in ordered_tracks:
                        ordered_tracks.append(track)
                theme.tracks = ordered_tracks
            except json.JSONDecodeError:
                pass
        
        result.append(ThemeResponse(
            name=theme.name,
            video_path=theme.video_path,
            video_filename=theme.video_filename,
            music_folder=theme.music_folder,
            tracks=theme.tracks,
            track_count=theme.track_count
        ))
    
    return result


@app.get("/api/themes/{theme_name}", response_model=ThemeResponse)
def get_theme(theme_name: str, db: Session = Depends(get_db)):
    """Obtém detalhes de um tema específico"""
    theme = scanner.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    # Aplicar ordem personalizada se existir
    order = db.query(PlaylistOrder).filter(
        PlaylistOrder.theme_name == theme_name
    ).first()
    
    if order:
        try:
            custom_order = json.loads(order.track_order)
            ordered_tracks = []
            for track in custom_order:
                if track in theme.tracks:
                    ordered_tracks.append(track)
            for track in theme.tracks:
                if track not in ordered_tracks:
                    ordered_tracks.append(track)
            theme.tracks = ordered_tracks
        except json.JSONDecodeError:
            pass
    
    return ThemeResponse(
        name=theme.name,
        video_path=theme.video_path,
        video_filename=theme.video_filename,
        music_folder=theme.music_folder,
        tracks=theme.tracks,
        track_count=theme.track_count
    )


@app.put("/api/themes/{theme_name}/order")
def update_playlist_order(
    theme_name: str, 
    request: PlaylistOrderRequest,
    db: Session = Depends(get_db)
):
    """Salva a ordem personalizada da playlist"""
    theme = scanner.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    # Verificar se já existe
    order = db.query(PlaylistOrder).filter(
        PlaylistOrder.theme_name == theme_name
    ).first()
    
    if order:
        order.track_order = json.dumps(request.tracks)
    else:
        order = PlaylistOrder(
            theme_name=theme_name,
            track_order=json.dumps(request.tracks)
        )
        db.add(order)
    
    db.commit()
    return {"message": "Ordem salva com sucesso"}


@app.post("/api/themes/reload")
def reload_themes():
    """Força recarregamento dos temas"""
    global scanner
    scanner = ThemeScanner()
    themes = scanner.scan_themes()
    return {"message": f"{len(themes)} tema(s) encontrado(s)"}


@app.get("/api/themes/{theme_name}/video")
def get_theme_video(theme_name: str):
    """Serve o arquivo de vídeo do tema para preview"""
    theme = scanner.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    if not os.path.exists(theme.video_path):
        raise HTTPException(status_code=404, detail="Arquivo de vídeo não encontrado")
    
    return FileResponse(
        theme.video_path,
        media_type="video/mp4",
        filename=theme.video_filename
    )


@app.get("/api/themes/{theme_name}/durations")
def get_theme_durations(theme_name: str):
    """Retorna durações de cada música e total da playlist"""
    theme = scanner.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    # Importar mutagen para ler durações
    try:
        from mutagen.mp3 import MP3
        has_mutagen = True
    except ImportError:
        has_mutagen = False
    
    def get_duration(filepath: str) -> float:
        if has_mutagen:
            try:
                audio = MP3(filepath)
                return audio.info.length
            except Exception:
                pass
        return 180.0  # Fallback 3 minutos
    
    def format_duration(seconds: float) -> str:
        mins, secs = divmod(int(seconds), 60)
        return f"{mins:02d}:{secs:02d}"
    
    durations = {}
    total_seconds = 0
    
    for track in theme.tracks:
        track_path = os.path.join(theme.music_folder, track)
        duration = get_duration(track_path)
        durations[track] = {
            "seconds": duration,
            "formatted": format_duration(duration)
        }
        total_seconds += duration
    
    return {
        "tracks": durations,
        "total_seconds": total_seconds,
        "total_formatted": format_duration(total_seconds)
    }


# Variável global para armazenar tema selecionado no preview
_selected_theme_name: str = None


@app.get("/api/preview/theme")
def get_preview_theme():
    """Retorna o tema selecionado para o preview"""
    global _selected_theme_name
    
    # Se não há tema selecionado, retornar o primeiro
    if not _selected_theme_name:
        themes = scanner.scan_themes()
        if themes:
            _selected_theme_name = themes[0].name
    
    theme = scanner.get_theme(_selected_theme_name) if _selected_theme_name else None
    
    if theme:
        return {
            "name": theme.name,
            "tracks": theme.tracks,
            "video_path": theme.video_path
        }
    return {"name": None, "tracks": [], "video_path": None}


@app.post("/api/preview/theme")
def set_preview_theme(request: StartStreamRequest):
    """Define o tema selecionado para o preview"""
    global _selected_theme_name
    
    theme = scanner.get_theme(request.theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    _selected_theme_name = request.theme_name
    return {"message": f"Tema '{request.theme_name}' selecionado", "name": request.theme_name}


# ============================================
# Rotas: Streaming
# ============================================

@app.get("/api/stream/status", response_model=StreamStatusResponse)
def get_stream_status():
    """Retorna o status atual da transmissão"""
    status = ffmpeg_manager.get_status()
    return StreamStatusResponse(
        is_live=status.is_live,
        status=status.status,
        theme_name=status.theme_name,
        current_track=status.current_track,
        uptime=ffmpeg_manager.get_uptime(),
        error_message=status.error_message
    )


@app.get("/api/stream/now-playing")
def get_now_playing():
    """Retorna informações da música tocando agora"""
    now_playing = ffmpeg_manager.get_now_playing()
    
    if not now_playing:
        return {
            "playing": False,
            "track_name": None,
            "track_index": 0,
            "total_tracks": 0,
            "current_time": 0,
            "duration": 0,
            "progress_percent": 0,
            "current_time_formatted": "00:00",
            "duration_formatted": "00:00"
        }
    
    def format_time(seconds: float) -> str:
        mins, secs = divmod(int(seconds), 60)
        return f"{mins:02d}:{secs:02d}"
    
    return {
        "playing": True,
        "track_name": now_playing.track_name,
        "track_index": now_playing.track_index,
        "total_tracks": now_playing.total_tracks,
        "current_time": now_playing.current_time,
        "duration": now_playing.duration,
        "progress_percent": now_playing.progress_percent,
        "current_time_formatted": format_time(now_playing.current_time),
        "duration_formatted": format_time(now_playing.duration)
    }

@app.post("/api/stream/start")
def start_stream(request: StartStreamRequest, db: Session = Depends(get_db)):
    """Inicia a transmissão com o tema especificado"""
    # Verificar se já está transmitindo
    if ffmpeg_manager.get_status().is_live:
        raise HTTPException(status_code=400, detail="Já existe uma transmissão ativa")
    
    # Obter tema
    theme = scanner.get_theme(request.theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    # Obter configurações
    settings = db.query(Settings).first()
    if not settings or not settings.stream_key:
        raise HTTPException(status_code=400, detail="Configure a Stream Key antes de iniciar")
    
    # Aplicar ordem personalizada se existir
    order = db.query(PlaylistOrder).filter(
        PlaylistOrder.theme_name == theme.name
    ).first()
    
    tracks = theme.tracks
    if order:
        try:
            custom_order = json.loads(order.track_order)
            ordered_tracks = []
            for track in custom_order:
                if track in tracks:
                    ordered_tracks.append(track)
            for track in tracks:
                if track not in ordered_tracks:
                    ordered_tracks.append(track)
            tracks = ordered_tracks
        except json.JSONDecodeError:
            pass
    
    # Gerar arquivo de playlist
    playlist_path = ffmpeg_manager.generate_playlist_file(
        theme.name,
        tracks,
        theme.music_folder
    )
    
    # Iniciar stream
    success = ffmpeg_manager.start_stream(
        video_path=theme.video_path,
        playlist_path=playlist_path,
        rtmp_url=settings.rtmp_url,
        stream_key=settings.stream_key,
        quality=settings.quality
    )
    
    if success:
        ffmpeg_manager.status.theme_name = theme.name
        ffmpeg_manager.status.current_track = tracks[0] if tracks else None
        return {"message": f"Transmissão iniciada com tema '{theme.name}'"}
    else:
        error = ffmpeg_manager.get_status().error_message
        raise HTTPException(status_code=500, detail=f"Erro ao iniciar: {error}")


@app.post("/api/stream/stop")
def stop_stream():
    """Para a transmissão"""
    if not ffmpeg_manager.get_status().is_live:
        raise HTTPException(status_code=400, detail="Não há transmissão ativa")
    
    success = ffmpeg_manager.stop_stream()
    if success:
        return {"message": "Transmissão encerrada"}
    else:
        raise HTTPException(status_code=500, detail="Erro ao parar transmissão")


@app.post("/api/stream/switch/{theme_name}")
def switch_theme(theme_name: str, db: Session = Depends(get_db)):
    """Troca o tema durante a transmissão"""
    if not ffmpeg_manager.get_status().is_live:
        raise HTTPException(status_code=400, detail="Não há transmissão ativa")
    
    # Obter tema
    theme = scanner.get_theme(theme_name)
    if not theme:
        raise HTTPException(status_code=404, detail="Tema não encontrado")
    
    # Obter configurações
    settings = db.query(Settings).first()
    if not settings or not settings.stream_key:
        raise HTTPException(status_code=400, detail="Stream Key não configurada")
    
    # Aplicar ordem personalizada
    order = db.query(PlaylistOrder).filter(
        PlaylistOrder.theme_name == theme.name
    ).first()
    
    tracks = theme.tracks
    if order:
        try:
            custom_order = json.loads(order.track_order)
            ordered_tracks = []
            for track in custom_order:
                if track in tracks:
                    ordered_tracks.append(track)
            for track in tracks:
                if track not in ordered_tracks:
                    ordered_tracks.append(track)
            tracks = ordered_tracks
        except json.JSONDecodeError:
            pass
    
    # Gerar playlist
    playlist_path = ffmpeg_manager.generate_playlist_file(
        theme.name,
        tracks,
        theme.music_folder
    )
    
    # Trocar tema
    success = ffmpeg_manager.switch_theme(
        video_path=theme.video_path,
        playlist_path=playlist_path,
        rtmp_url=settings.rtmp_url,
        stream_key=settings.stream_key,
        quality=settings.quality
    )
    
    if success:
        ffmpeg_manager.status.theme_name = theme.name
        ffmpeg_manager.status.current_track = tracks[0] if tracks else None
        return {"message": f"Tema trocado para '{theme.name}'"}
    else:
        raise HTTPException(status_code=500, detail="Erro ao trocar tema")


# ============================================
# Rotas: Configurações
# ============================================

@app.get("/api/settings", response_model=SettingsResponse)
def get_settings(db: Session = Depends(get_db)):
    """Obtém as configurações de streaming"""
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)
        db.commit()
    
    return SettingsResponse(
        rtmp_url=settings.rtmp_url,
        stream_key=settings.stream_key,
        quality=settings.quality
    )


@app.put("/api/settings")
def update_settings(request: SettingsRequest, db: Session = Depends(get_db)):
    """Atualiza as configurações de streaming"""
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)
    
    settings.rtmp_url = request.rtmp_url
    settings.stream_key = request.stream_key
    settings.quality = request.quality
    
    db.commit()
    return {"message": "Configurações salvas"}


# ============================================
# Health Check
# ============================================

@app.get("/api/health")
def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Live Streamer API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7201)
