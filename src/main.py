"""Ponto de entrada da aplicação FastAPI.

Aqui centralizamos:
- criação da app;
- configuração de CORS;
- registro de rotas e handlers globais;
- lifecycle (startup/shutdown) com bootstrap do banco.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1.router import api_router
from app.application.exceptions import AppError
from app.core.config import get_settings
from app.infrastructure.bootstrap import seed_default_users
from app.infrastructure.db import SessionLocal, create_schema

# Carrega configurações (variáveis de ambiente + defaults) uma única vez.
settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Orquestra o ciclo de vida da aplicação.

    Startup:
    - cria o schema automaticamente quando habilitado;
    - faz o seed de usuários padrão para permitir login inicial.

    Shutdown:
    - nada a encerrar no momento.
    """
    if settings.auto_create_schema:
        create_schema()
    try:
        with SessionLocal() as session:
            seed_default_users(session)
    except SQLAlchemyError:
        # Evita falha total no startup caso o banco ainda não esteja pronto.
        pass
    yield


# Instância principal da API (nome/versão usados em docs e OpenAPI).
app = FastAPI(title=settings.app_name, version='0.2.0', lifespan=lifespan)

# Configura CORS para permitir chamadas do frontend (browser).
allowed_origins = [origin.strip() for origin in settings.cors_allow_origins.split(',') if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Registra todas as rotas v1 da aplicação.
app.include_router(api_router)


# Handler global para erros de negócio previstos.
@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    """Converte erro de regra de negócio em resposta HTTP padronizada."""
    return JSONResponse(status_code=exc.status_code, content={'detail': exc.message})


# Endpoint simples de saúde para monitoramento/uptime checks.
@app.get('/health', tags=['Health'])
def health() -> dict[str, str]:
    """Endpoint simples para verificar se API está viva."""
    return {'status': 'ok'}
