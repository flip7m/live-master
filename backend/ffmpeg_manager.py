"""
FFmpeg Manager - Gerencia o processo de streaming
Combina captura de tela do browser com áudio da playlist
"""
import os
import subprocess
import threading
import time
from typing import Optional, List
from dataclasses import dataclass
from datetime import datetime

# Tentar importar mutagen para ler duração dos MP3s
try:
    from mutagen.mp3 import MP3
    HAS_MUTAGEN = True
except ImportError:
    HAS_MUTAGEN = False


@dataclass
class TrackInfo:
    """Informações de uma faixa"""
    filename: str
    path: str
    duration: float  # segundos


@dataclass
class NowPlaying:
    """Música tocando agora"""
    track_name: str
    track_index: int
    total_tracks: int
    current_time: float  # segundos na música atual
    duration: float  # duração total da música em segundos
    progress_percent: float  # 0-100


@dataclass
class StreamStatus:
    """Status atual da transmissão"""
    is_live: bool
    status: str  # 'offline', 'connecting', 'live', 'error'
    theme_name: Optional[str]
    current_track: Optional[str]
    start_time: Optional[datetime]
    error_message: Optional[str]


class FFmpegManager:
    """Gerenciador do streaming - captura browser + áudio"""
    
    def __init__(self):
        self.xvfb_process: Optional[subprocess.Popen] = None
        self.chromium_process: Optional[subprocess.Popen] = None
        self.ffmpeg_process: Optional[subprocess.Popen] = None
        
        self.status = StreamStatus(
            is_live=False,
            status='offline',
            theme_name=None,
            current_track=None,
            start_time=None,
            error_message=None
        )
        
        self.data_path = os.getenv("DATA_PATH", "./data")
        self._lock = threading.Lock()
        
        # Display virtual
        self.display = ":99"
        self.resolution = "1920x1080"
        
        # Rastreamento de playlist
        self.playlist_tracks: List[TrackInfo] = []
        self.playlist_total_duration: float = 0
        self.stream_start_time: Optional[datetime] = None
    
    def _get_mp3_duration(self, filepath: str) -> float:
        """Obtém duração de um arquivo MP3 em segundos"""
        if HAS_MUTAGEN:
            try:
                audio = MP3(filepath)
                return audio.info.length
            except Exception:
                pass
        return 180.0
    
    def _load_track_durations(self, tracks: List[str], music_folder: str) -> None:
        """Carrega durações de todas as faixas"""
        self.playlist_tracks = []
        total = 0
        
        for track in tracks:
            path = os.path.join(music_folder, track)
            duration = self._get_mp3_duration(path)
            self.playlist_tracks.append(TrackInfo(
                filename=track,
                path=path,
                duration=duration
            ))
            total += duration
        
        self.playlist_total_duration = total
    
    def get_now_playing(self) -> Optional[NowPlaying]:
        """Calcula qual música está tocando baseado no tempo decorrido"""
        if not self.status.is_live or not self.stream_start_time:
            return None
        
        if not self.playlist_tracks:
            return None
        
        elapsed = (datetime.now() - self.stream_start_time).total_seconds()
        
        if self.playlist_total_duration > 0:
            elapsed_in_playlist = elapsed % self.playlist_total_duration
        else:
            elapsed_in_playlist = 0
        
        accumulated = 0
        for i, track in enumerate(self.playlist_tracks):
            if accumulated + track.duration > elapsed_in_playlist:
                current_time = elapsed_in_playlist - accumulated
                progress = (current_time / track.duration * 100) if track.duration > 0 else 0
                
                self.status.current_track = track.filename
                
                return NowPlaying(
                    track_name=track.filename.replace('.mp3', ''),
                    track_index=i + 1,
                    total_tracks=len(self.playlist_tracks),
                    current_time=current_time,
                    duration=track.duration,
                    progress_percent=min(progress, 100)
                )
            accumulated += track.duration
        
        if self.playlist_tracks:
            track = self.playlist_tracks[0]
            return NowPlaying(
                track_name=track.filename.replace('.mp3', ''),
                track_index=1,
                total_tracks=len(self.playlist_tracks),
                current_time=0,
                duration=track.duration,
                progress_percent=0
            )
        
        return None
    
    def _start_xvfb(self) -> bool:
        """Inicia o Virtual Framebuffer"""
        try:
            subprocess.run(["pkill", "-f", f"Xvfb {self.display}"], 
                          capture_output=True, timeout=5)
            time.sleep(0.5)
            
            cmd = [
                "Xvfb", self.display,
                "-screen", "0", f"{self.resolution}x24",
                "-ac"
            ]
            
            self.xvfb_process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            time.sleep(1)
            return self.xvfb_process.poll() is None
            
        except Exception as e:
            print(f"Erro Xvfb: {e}")
            return False
    
    def _start_chromium(self, preview_url: str) -> bool:
        """Inicia o Chromium no virtual display"""
        try:
            env = os.environ.copy()
            env["DISPLAY"] = self.display
            
            # Iniciar unclutter para esconder o mouse após 0.5 segundos de inatividade
            try:
                subprocess.Popen(
                    ["unclutter", "-idle", "0.5", "-root"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
            except Exception as e:
                print(f"Erro ao iniciar unclutter: {e}")

            # Criar diretório temporário para user-data
            user_data_dir = f"/tmp/chrome_user_data_{int(time.time())}"
            os.makedirs(user_data_dir, exist_ok=True)
            
            # Criar preferências para desabilitar tradução
            default_dir = os.path.join(user_data_dir, "Default")
            os.makedirs(default_dir, exist_ok=True)
            
            import json
            prefs = {
                "translate": {"enabled": False},
                "profile": {
                    "content_settings": {
                        "exceptions": {
                            "notifications": {"*": {"setting": 2}}
                        }
                    }
                },
                "credentials_enable_service": False,
                "credentials_enable_autosignin": False
            }
            
            with open(os.path.join(default_dir, "Preferences"), "w") as f:
                json.dump(prefs, f)

            cmd = [
                "chromium",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                f"--user-data-dir={user_data_dir}",
                "--window-size=1920,1080",
                "--window-position=0,0",
                "--kiosk",
                "--autoplay-policy=no-user-gesture-required",
                "--start-fullscreen",
                "--disable-infobars",
                "--hide-scrollbars",
                "--check-for-update-interval=31536000",
                "--disable-features=Translate,TranslateUI,OptimizationHints,MediaRouter,CalculateNativeWinOcclusion,InterestFeedContentSuggestions",
                "--disable-translate",
                "--disable-notifications",
                "--disable-popup-blocking",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-blink-features=AutomationControlled",
                "--lang=pt-BR",
                "--disable-save-password-bubble",
                "--password-store=basic",
                preview_url
            ]
            
            self.chromium_process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            # Automação para fechar popups (Executa em thread separada)
            def close_popups():
                time.sleep(5)  # Esperar browser abrir
                # Enviar ESC várias vezes para fechar qualquer popup de tradução/password
                for _ in range(5):
                    try:
                        subprocess.run(
                            ["xdotool", "key", "Escape"], 
                            env=env, 
                            stdout=subprocess.DEVNULL, 
                            stderr=subprocess.DEVNULL
                        )
                        time.sleep(0.5)
                    except:
                        pass
                
                # Sequência agressiva para esconder cursor
                try:
                    # Clica no centro
                    subprocess.run(["xdotool", "mousemove", "960", "540", "click", "1"], env=env)
                    time.sleep(0.2)
                    
                    # Move para o infinito (canto) repetidamente
                    for _ in range(3):
                        subprocess.run(["xdotool", "mousemove", "0", "0"], env=env)
                        time.sleep(0.1)
                        # Tenta mover para fora da tela (negativo as vezes funciona em alguns WMs, mas 0 0 é seguro)
                        subprocess.run(["xdotool", "mousemove", "2000", "2000"], env=env)
                        time.sleep(0.1)
                except:
                   pass

            threading.Thread(target=close_popups, daemon=True).start()
            
            time.sleep(3)
            return self.chromium_process.poll() is None
            
        except Exception as e:
            print(f"Erro Chromium: {e}")
            return False
    
    def start_stream(
        self,
        video_path: str,
        playlist_path: str,
        rtmp_url: str,
        stream_key: str,
        quality: str = "1080p",
        show_overlay: bool = True
    ) -> bool:
        """Inicia a transmissão capturando a tela do browser + áudio"""
        with self._lock:
            if self.ffmpeg_process and self.ffmpeg_process.poll() is None:
                return False
            
            self.status.status = 'connecting'
            
            # 1. Iniciar Xvfb
            if not self._start_xvfb():
                self.status = StreamStatus(
                    is_live=False, status='error', theme_name=None,
                    current_track=None, start_time=None,
                    error_message="Falha ao iniciar Xvfb"
                )
                return False
            
            # 2. Iniciar Chromium com preview
            preview_url = "http://localhost:7205/preview.html"
            if not self._start_chromium(preview_url):
                self._stop_all()
                self.status = StreamStatus(
                    is_live=False, status='error', theme_name=None,
                    current_track=None, start_time=None,
                    error_message="Falha ao iniciar Chromium"
                )
                return False
            
            # Aguardar página carregar
            time.sleep(2)
            
            # 3. Configurar FFmpeg com captura de tela + áudio
            env = os.environ.copy()
            env["DISPLAY"] = self.display
            
            rtmp_full = f"{rtmp_url}/{stream_key}"
            
            # Bitrate baseado na qualidade
            video_bitrate = "4500k" if quality == "1080p" else "3000k"
            
            cmd = [
                "ffmpeg",
                "-y",
                # Captura de tela do X11
                "-f", "x11grab",
                "-video_size", self.resolution,
                "-framerate", "30",
                "-i", self.display,
                # Áudio da playlist
                "-stream_loop", "-1",
                "-f", "concat",
                "-safe", "0",
                "-i", playlist_path,
                # Mapping
                "-map", "0:v",  # Vídeo do X11
                "-map", "1:a",  # Áudio da playlist
                # Encoding de vídeo
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-tune", "zerolatency",
                "-b:v", video_bitrate,
                "-maxrate", video_bitrate,
                "-bufsize", f"{int(video_bitrate.replace('k', '')) * 2}k",
                "-pix_fmt", "yuv420p",
                "-g", "60",
                "-keyint_min", "60",
                # Encoding de áudio
                "-c:a", "aac",
                "-b:a", "192k",
                "-ar", "44100",
                # Output
                "-f", "flv",
                rtmp_full
            ]
            
            try:
                self.ffmpeg_process = subprocess.Popen(
                    cmd,
                    env=env,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                
                time.sleep(3)
                
                if self.ffmpeg_process.poll() is None:
                    now = datetime.now()
                    self.stream_start_time = now
                    self.status = StreamStatus(
                        is_live=True,
                        status='live',
                        theme_name=None,
                        current_track=None,
                        start_time=now,
                        error_message=None
                    )
                    return True
                else:
                    stderr = ""
                    if self.ffmpeg_process.stderr:
                        stderr = self.ffmpeg_process.stderr.read().decode('utf-8', errors='ignore')
                    
                    self._stop_all()
                    self.status = StreamStatus(
                        is_live=False,
                        status='error',
                        theme_name=None,
                        current_track=None,
                        start_time=None,
                        error_message=stderr[-500:] if stderr else "FFmpeg failed"
                    )
                    return False
                    
            except Exception as e:
                self._stop_all()
                self.status = StreamStatus(
                    is_live=False, status='error', theme_name=None,
                    current_track=None, start_time=None,
                    error_message=str(e)
                )
                return False
    
    def _stop_all(self):
        """Para todos os processos"""
        # FFmpeg
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
            try:
                self.ffmpeg_process.wait(timeout=5)
            except:
                self.ffmpeg_process.kill()
            self.ffmpeg_process = None
        
        # Chromium
        if self.chromium_process:
            self.chromium_process.terminate()
            try:
                self.chromium_process.wait(timeout=5)
            except:
                self.chromium_process.kill()
            self.chromium_process = None
        
        # Xvfb
        if self.xvfb_process:
            self.xvfb_process.terminate()
            try:
                self.xvfb_process.wait(timeout=5)
            except:
                self.xvfb_process.kill()
            self.xvfb_process = None
    
    def stop_stream(self) -> bool:
        """Para a transmissão"""
        with self._lock:
            self._stop_all()
            self.stream_start_time = None
            self.playlist_tracks = []
            self.status = StreamStatus(
                is_live=False,
                status='offline',
                theme_name=None,
                current_track=None,
                start_time=None,
                error_message=None
            )
            return True
    
    def switch_theme(
        self,
        video_path: str,
        playlist_path: str,
        rtmp_url: str,
        stream_key: str,
        quality: str = "1080p"
    ) -> bool:
        """Troca de tema - reinicia o stream"""
        self.stop_stream()
        time.sleep(1)
        return self.start_stream(video_path, playlist_path, rtmp_url, stream_key, quality)
    
    def get_status(self) -> StreamStatus:
        """Retorna status atual"""
        with self._lock:
            # Verificar se processos ainda estão rodando
            if self.ffmpeg_process and self.ffmpeg_process.poll() is not None:
                self._stop_all()
                self.status = StreamStatus(
                    is_live=False,
                    status='offline',
                    theme_name=None,
                    current_track=None,
                    start_time=None,
                    error_message="Stream ended unexpectedly"
                )
            
            return self.status
    
    def get_uptime(self) -> Optional[str]:
        """Retorna tempo de transmissão formatado"""
        if not self.status.start_time:
            return None
        
        delta = datetime.now() - self.status.start_time
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def generate_playlist_file(self, theme_name: str, tracks: list, music_folder: str) -> str:
        """Gera arquivo playlist.txt para FFmpeg concat"""
        self._load_track_durations(tracks, music_folder)
        
        playlist_path = os.path.join(self.data_path, f"playlist_{theme_name}.txt")
        
        with open(playlist_path, 'w', encoding='utf-8') as f:
            for track in tracks:
                track_path = os.path.join(music_folder, track)
                f.write(f"file '{track_path}'\n")
        
        return playlist_path


# Instância global
ffmpeg_manager = FFmpegManager()
