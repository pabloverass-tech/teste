"""Endpoints de autenticação e identidade."""

import base64
import hashlib
import hmac
import time
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse

from app.api.deps import get_auth_service, get_current_user
from app.api.v1.schemas import LoginIn, TokenOut, UserOut
from app.application.exceptions import AppError
from app.application.services import AuthService
from app.core.config import get_settings
from app.core.security import create_access_token
from app.domain.entities import User

router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post(
    '/login',
    response_model=TokenOut,
    summary='Autenticar usuário',
    description='Valida usuário e senha e retorna JWT para acessar os demais endpoints protegidos.',
)
def login(data: LoginIn, auth_service: AuthService = Depends(get_auth_service)) -> TokenOut:
    """Recebe credenciais e devolve token de acesso."""
    user = auth_service.authenticate(data.username, data.password)
    token = create_access_token(subject=user.username, role=user.role.value)
    return TokenOut(access_token=token)


@router.get(
    '/me',
    response_model=UserOut,
    summary='Dados do usuário logado',
    description='Retorna perfil e vínculo do usuário autenticado (admin ou instrutor).',
)
def me(user: User = Depends(get_current_user)) -> UserOut:
    """Retorna dados básicos do usuário autenticado."""
    return UserOut(username=user.username, role=user.role, instructor_id=user.instructor_id, active=user.active)


def _oauth_state_secret() -> str:
    settings = get_settings()
    return settings.jwt_secret


def _create_oauth_state() -> str:
    ts = str(int(time.time()))
    sig = hmac.new(_oauth_state_secret().encode(), ts.encode(), hashlib.sha256).digest()
    token = base64.urlsafe_b64encode(sig).decode().rstrip('=')
    return f'{ts}.{token}'


def _verify_oauth_state(state: str, max_age_seconds: int = 600) -> bool:
    try:
        ts_str, token = state.split('.', 1)
        ts = int(ts_str)
    except ValueError:
        return False
    if int(time.time()) - ts > max_age_seconds:
        return False
    sig = hmac.new(_oauth_state_secret().encode(), ts_str.encode(), hashlib.sha256).digest()
    expected = base64.urlsafe_b64encode(sig).decode().rstrip('=')
    return hmac.compare_digest(token, expected)


@router.get('/google/login', summary='Iniciar OAuth Google')
def google_login() -> RedirectResponse:
    """Redireciona para o consentimento do Google OAuth."""
    settings = get_settings()
    if not settings.google_client_id or not settings.google_redirect_uri:
        return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_not_configured')

    state = _create_oauth_state()
    params = {
        'client_id': settings.google_client_id,
        'redirect_uri': settings.google_redirect_uri,
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'prompt': 'consent',
        'access_type': 'online',
    }
    url = f'https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}'
    return RedirectResponse(url=url)


@router.get('/google/callback', summary='Callback OAuth Google')
async def google_callback(
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    auth_service: AuthService = Depends(get_auth_service),
) -> RedirectResponse:
    """Processa callback do Google e redireciona com JWT."""
    settings = get_settings()
    if error:
        return RedirectResponse(url=f'{settings.frontend_app_url}/login?error={error}')
    if not code or not state or not _verify_oauth_state(state):
        return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_state')

    if not settings.google_client_id or not settings.google_client_secret or not settings.google_redirect_uri:
        return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_not_configured')

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            token_response = await client.post(
                'https://oauth2.googleapis.com/token',
                data={
                    'code': code,
                    'client_id': settings.google_client_id,
                    'client_secret': settings.google_client_secret,
                    'redirect_uri': settings.google_redirect_uri,
                    'grant_type': 'authorization_code',
                },
            )
            if token_response.status_code >= 400:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_token')

            token_data = token_response.json()
            id_token = token_data.get('id_token')
            if not id_token:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_id_token')

            info_response = await client.get(
                'https://oauth2.googleapis.com/tokeninfo',
                params={'id_token': id_token},
            )
            if info_response.status_code >= 400:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_tokeninfo')

            info = info_response.json()
            email = info.get('email')
            email_verified = info.get('email_verified') in (True, 'true', 'True')
            if not email or not email_verified:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_email')

            allowed_domains = [item.strip() for item in settings.google_allowed_domains.split(',') if item.strip()]
            allowed_emails = [item.strip().lower() for item in settings.google_allowed_emails.split(',') if item.strip()]
            if allowed_domains:
                domain = email.split('@')[-1].lower()
                if domain not in allowed_domains:
                    return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_domain')
            if allowed_emails and email.lower() not in allowed_emails:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_email_not_allowed')

            try:
                user = auth_service.authenticate_external(email)
            except AppError:
                return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_not_allowed')
            token = create_access_token(subject=user.username, role=user.role.value)
            return RedirectResponse(url=f'{settings.frontend_app_url}/oauth/google/callback?token={token}')
    except httpx.HTTPError:
        return RedirectResponse(url=f'{settings.frontend_app_url}/login?error=oauth_http')
