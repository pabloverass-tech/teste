"""Configuração global dos testes (pytest).

Este arquivo cria banco de teste isolado, reinicia dados entre testes
e disponibiliza fixtures utilitárias.
"""

from collections.abc import Generator
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Usa um hash alternativo nos testes para evitar dependência do backend bcrypt.
os.environ.setdefault('PASSWORD_HASH_SCHEME', 'pbkdf2_sha256')

from app.infrastructure.bootstrap import seed_default_users
from app.infrastructure.db import get_db_session
from app.infrastructure.models import Base
from main import app

# URL do banco de teste (SQLite local por padrão).
TEST_DATABASE_URL = os.getenv('TEST_DATABASE_URL', 'sqlite+pysqlite:///./.test.db')

# Engine/Sessão específicos para teste.
connect_args = {'check_same_thread': False} if TEST_DATABASE_URL.startswith('sqlite') else {}
engine = create_engine(TEST_DATABASE_URL, connect_args=connect_args)
TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, class_=Session)


def override_get_db() -> Generator[Session, None, None]:
    """Substitui a dependência de banco da API durante os testes."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope='session', autouse=True)
def setup_database() -> Generator[None, None, None]:
    """Prepara estrutura do banco uma vez por sessão de testes."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def reset_data() -> Generator[None, None, None]:
    """Reseta dados a cada teste para evitar dependência entre cenários."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as session:
        seed_default_users(session)
    yield


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Retorna cliente HTTP para testar endpoints FastAPI."""
    app.dependency_overrides[get_db_session] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def make_auth_header(client: TestClient):
    """Factory para gerar header Authorization com token válido."""

    def _factory(username: str, password: str) -> dict[str, str]:
        response = client.post('/api/v1/auth/login', json={'username': username, 'password': password})
        assert response.status_code == 200
        token = response.json()['access_token']
        return {'Authorization': f'Bearer {token}'}

    return _factory
