"""
SQLAlchemy Models
"""
from sqlalchemy import Column, Integer, String, Text, Boolean
from database import Base


class Settings(Base):
    """Configurações de streaming"""
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, default=1)
    rtmp_url = Column(String(500), default="rtmp://a.rtmp.youtube.com/live2")
    stream_key = Column(String(500), default="")
    quality = Column(String(10), default="720p")  # 720p ou 1080p


class PlaylistOrder(Base):
    """Ordem personalizada das playlists por tema"""
    __tablename__ = "playlist_order"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    theme_name = Column(String(100), unique=True, nullable=False)
    track_order = Column(Text, nullable=False)  # JSON array com ordem dos arquivos
