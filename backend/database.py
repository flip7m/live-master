"""
Database connection and session management
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATA_PATH = os.getenv("DATA_PATH", "./data")
DATABASE_URL = f"sqlite:///{DATA_PATH}/config.db"

# Criar diretório se não existir
os.makedirs(DATA_PATH, exist_ok=True)

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency para obter sessão do banco"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Inicializa o banco de dados criando as tabelas"""
    from models import Base
    Base.metadata.create_all(bind=engine)
