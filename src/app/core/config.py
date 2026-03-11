"""Configurações globais da aplicação.

Usa BaseSettings para ler variáveis de ambiente automaticamente.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Modelo central de configuração da API."""

    # Lê valores de `.env` quando existir.
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    app_name: str = 'Destack Autoescola API'
    jwt_secret: str = 'change-this-secret'
    jwt_algorithm: str = 'HS256'
    access_token_exp_minutes: int = 60
    password_hash_scheme: str = 'bcrypt'
    database_url: str = 'postgresql+psycopg://postgres:postgres@localhost:5432/destack'
    auto_create_schema: bool = False
    cors_allow_origins: str = 'http://localhost:5173,http://127.0.0.1:5173'
    frontend_app_url: str = 'http://localhost:5173'
    google_client_id: str = ''
    google_client_secret: str = ''
    google_redirect_uri: str = 'http://127.0.0.1:8000/api/v1/auth/google/callback'
    google_allowed_domains: str = ''
    google_allowed_emails: str = ''


@lru_cache
def get_settings() -> Settings:
    """Retorna configuração em cache para evitar recriação a cada request."""
    return Settings()
