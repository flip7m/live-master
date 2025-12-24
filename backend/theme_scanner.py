"""
Theme Scanner - Detecta temas automaticamente na pasta assets
"""
import os
import json
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class Theme:
    """Representa um tema detectado"""
    name: str
    video_path: str
    video_filename: str
    music_folder: str
    tracks: List[str]
    track_count: int


class ThemeScanner:
    """Scanner de temas na pasta assets"""
    
    def __init__(self, assets_path: str = None):
        self.assets_path = assets_path or os.getenv("ASSETS_PATH", "./assets")
    
    def scan_themes(self) -> List[Theme]:
        """
        Escaneia a pasta assets e retorna lista de temas.
        Estrutura esperada: assets/{tema}/musicas/*.mp3 + video/*.mp4
        """
        themes = []
        
        if not os.path.exists(self.assets_path):
            return themes
        
        # Iterar sobre pastas em assets/
        for theme_name in os.listdir(self.assets_path):
            theme_path = os.path.join(self.assets_path, theme_name)
            
            if not os.path.isdir(theme_path):
                continue
            
            # Verificar estrutura: musicas/ e video/
            music_folder = os.path.join(theme_path, "musicas")
            video_folder = os.path.join(theme_path, "video")
            
            if not os.path.isdir(music_folder) or not os.path.isdir(video_folder):
                continue
            
            # Encontrar vídeo (.mp4)
            video_file = self._find_video(video_folder)
            if not video_file:
                continue
            
            # Listar músicas (.mp3)
            tracks = self._list_tracks(music_folder)
            if not tracks:
                continue
            
            theme = Theme(
                name=theme_name,
                video_path=os.path.join(video_folder, video_file),
                video_filename=video_file,
                music_folder=music_folder,
                tracks=tracks,
                track_count=len(tracks)
            )
            themes.append(theme)
        
        return themes
    
    def _find_video(self, video_folder: str) -> Optional[str]:
        """Encontra o primeiro arquivo .mp4 na pasta"""
        for file in os.listdir(video_folder):
            if file.lower().endswith('.mp4'):
                return file
        return None
    
    def _list_tracks(self, music_folder: str) -> List[str]:
        """Lista todos os arquivos .mp3 na pasta"""
        tracks = []
        for file in os.listdir(music_folder):
            if file.lower().endswith('.mp3'):
                tracks.append(file)
        return sorted(tracks)
    
    def get_theme(self, theme_name: str) -> Optional[Theme]:
        """Retorna um tema específico pelo nome"""
        themes = self.scan_themes()
        for theme in themes:
            if theme.name == theme_name:
                return theme
        return None


# Instância global
scanner = ThemeScanner()
