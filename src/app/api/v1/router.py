"""Roteador raiz da versão v1 da API."""

from fastapi import APIRouter

from app.api.v1 import auth, lessons, registry, reports, users, waitlist

# Prefixo comum para versionamento das rotas.
api_router = APIRouter(prefix='/api/v1')

# Registro dos módulos de rota.
api_router.include_router(auth.router)
api_router.include_router(registry.router)
api_router.include_router(lessons.router)
api_router.include_router(waitlist.router)
api_router.include_router(reports.router)
api_router.include_router(users.router)
