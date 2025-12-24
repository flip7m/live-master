"""
Browser Stream - Captura a tela do browser e transmite via FFmpeg
Usa Chromium headless + Xvfb para renderizar a página de preview
"""
import os
import subprocess
import threading
import time
import signal
from typing import Optional


class BrowserStreamer:
    """Captura a tela do browser e transmite para RTMP"""
    
    def __init__(self):
        self.xvfb_process: Optional[subprocess.Popen] = None
        self.chromium_process: Optional[subprocess.Popen] = None
        self.ffmpeg_process: Optional[subprocess.Popen] = None
        self.is_streaming = False
        self.display = ":99"
        self.resolution = "1920x1080"
        self.framerate = 30
    
    def start_xvfb(self) -> bool:
        """Inicia o Virtual Framebuffer"""
        try:
            # Parar instância anterior se existir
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
            
            if self.xvfb_process.poll() is None:
                print(f"✓ Xvfb iniciado no display {self.display}")
                return True
            else:
                print("✗ Falha ao iniciar Xvfb")
                return False
                
        except Exception as e:
            print(f"✗ Erro ao iniciar Xvfb: {e}")
            return False
    
    def start_chromium(self, url: str) -> bool:
        """Inicia o Chromium no virtual display"""
        try:
            env = os.environ.copy()
            env["DISPLAY"] = self.display
            
            cmd = [
                "chromium",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--disable-software-rasterizer",
                "--window-size=1920,1080",
                "--window-position=0,0",
                "--kiosk",
                "--autoplay-policy=no-user-gesture-required",
                "--start-fullscreen",
                "--disable-infobars",
                "--hide-scrollbars",
                url
            ]
            
            self.chromium_process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            time.sleep(3)
            
            if self.chromium_process.poll() is None:
                print(f"✓ Chromium iniciado acessando {url}")
                return True
            else:
                print("✗ Falha ao iniciar Chromium")
                return False
                
        except Exception as e:
            print(f"✗ Erro ao iniciar Chromium: {e}")
            return False
    
    def start_ffmpeg_stream(self, rtmp_url: str, stream_key: str) -> bool:
        """Inicia captura de tela e streaming via FFmpeg"""
        try:
            env = os.environ.copy()
            env["DISPLAY"] = self.display
            
            rtmp_full = f"{rtmp_url}/{stream_key}"
            
            cmd = [
                "ffmpeg",
                "-y",
                # Captura do X11
                "-f", "x11grab",
                "-video_size", self.resolution,
                "-framerate", str(self.framerate),
                "-i", self.display,
                # Encoding de vídeo
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-tune", "zerolatency",
                "-b:v", "4500k",
                "-maxrate", "4500k",
                "-bufsize", "9000k",
                "-pix_fmt", "yuv420p",
                "-g", "60",
                # Sem áudio por enquanto (será adicionado depois)
                "-an",
                # Output
                "-f", "flv",
                rtmp_full
            ]
            
            self.ffmpeg_process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            time.sleep(2)
            
            if self.ffmpeg_process.poll() is None:
                print(f"✓ FFmpeg streaming para {rtmp_url}")
                self.is_streaming = True
                return True
            else:
                stderr = self.ffmpeg_process.stderr.read().decode('utf-8', errors='ignore')
                print(f"✗ Falha no FFmpeg: {stderr[-500:]}")
                return False
                
        except Exception as e:
            print(f"✗ Erro ao iniciar FFmpeg: {e}")
            return False
    
    def start_stream(self, preview_url: str, rtmp_url: str, stream_key: str) -> bool:
        """Inicia todo o pipeline de streaming"""
        print("🎬 Iniciando streaming da tela do browser...")
        
        # 1. Iniciar Xvfb
        if not self.start_xvfb():
            return False
        
        # 2. Iniciar Chromium
        if not self.start_chromium(preview_url):
            self.stop_stream()
            return False
        
        # Aguardar página carregar
        time.sleep(2)
        
        # 3. Iniciar FFmpeg
        if not self.start_ffmpeg_stream(rtmp_url, stream_key):
            self.stop_stream()
            return False
        
        print("✓ Streaming iniciado com sucesso!")
        return True
    
    def stop_stream(self):
        """Para todos os processos"""
        print("🛑 Parando streaming...")
        self.is_streaming = False
        
        # Parar FFmpeg
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
            try:
                self.ffmpeg_process.wait(timeout=5)
            except:
                self.ffmpeg_process.kill()
            self.ffmpeg_process = None
        
        # Parar Chromium
        if self.chromium_process:
            self.chromium_process.terminate()
            try:
                self.chromium_process.wait(timeout=5)
            except:
                self.chromium_process.kill()
            self.chromium_process = None
        
        # Parar Xvfb
        if self.xvfb_process:
            self.xvfb_process.terminate()
            try:
                self.xvfb_process.wait(timeout=5)
            except:
                self.xvfb_process.kill()
            self.xvfb_process = None
        
        print("✓ Streaming parado")
    
    def get_status(self) -> dict:
        """Retorna status atual"""
        return {
            "is_streaming": self.is_streaming,
            "xvfb_running": self.xvfb_process is not None and self.xvfb_process.poll() is None,
            "chromium_running": self.chromium_process is not None and self.chromium_process.poll() is None,
            "ffmpeg_running": self.ffmpeg_process is not None and self.ffmpeg_process.poll() is None,
        }


# Instância global
browser_streamer = BrowserStreamer()


if __name__ == "__main__":
    # Teste
    streamer = BrowserStreamer()
    
    # Iniciar
    success = streamer.start_stream(
        preview_url="http://localhost:7205/preview.html",
        rtmp_url="rtmp://a.rtmp.youtube.com/live2",
        stream_key="TEST_KEY"
    )
    
    if success:
        print("Streaming por 30 segundos...")
        time.sleep(30)
    
    streamer.stop_stream()
