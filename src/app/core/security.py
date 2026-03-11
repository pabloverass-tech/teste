"""Funções de segurança: hash de senha e tokens JWT."""

from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt
from passlib.context import CryptContext
from passlib.exc import UnknownHashError

from app.core.config import get_settings

# Contexto que define algoritmo de hash das senhas.
# O esquema pode ser configurado via Settings (ex.: PASSWORD_HASH_SCHEME).
settings = get_settings()
pwd_context = CryptContext(
    schemes=[settings.password_hash_scheme],
    deprecated='auto',
    bcrypt__truncate_error=False,
)


def hash_password(password: str) -> str:
    """Gera hash seguro para salvar senha no banco."""
    return pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Compara senha em texto com hash salvo no banco."""
    if password_hash.startswith('$2'):
        try:
            return bcrypt.checkpw(password.encode(), password_hash.encode())
        except ValueError:
            return False
    try:
        return pwd_context.verify(password, password_hash)
    except UnknownHashError:
        return False


def create_access_token(subject: str, role: str, expires_minutes: int | None = None) -> str:
    """Cria JWT com usuário, perfil e expiração."""
    settings = get_settings()
    minutes = expires_minutes or settings.access_token_exp_minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    payload = {'sub': subject, 'role': role, 'exp': expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    """Valida e decodifica JWT recebido no header Authorization."""
    settings = get_settings()
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as err:
        raise ValueError('Token inválido') from err
