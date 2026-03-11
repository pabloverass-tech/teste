"""Configuração de engine/sessão do SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.infrastructure.models import Base

settings = get_settings()

# Engine é a conexão principal com o banco.
engine = create_engine(settings.database_url, pool_pre_ping=True)

# Fábrica de sessões para uso por request.
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def get_db_session() -> Generator[Session, None, None]:
    """Dependency FastAPI: abre sessão e fecha no final do request."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def create_schema() -> None:
    """Cria todas as tabelas do metadata atual."""
    Base.metadata.create_all(bind=engine)
