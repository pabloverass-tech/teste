"""Dependências compartilhadas da API.

Centraliza injeção de serviços e autenticação/autorização.
"""

from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.application.exceptions import AppError
from app.application.services import (
    AuthService,
    LessonService,
    RegistryService,
    ReportService,
    SettingsService,
    UserService,
    WaitlistService,
)
from app.core.security import decode_access_token
from app.domain.entities import User
from app.domain.enums import UserRole
from app.infrastructure.db import get_db_session
from app.infrastructure.settings import SettingsRepository as SqlAlchemySettingsRepository
from app.infrastructure.audit import AuditRepository
from app.infrastructure.sqlalchemy_repositories import (
    SqlAlchemyInstructorRepository,
    SqlAlchemyLessonRepository,
    SqlAlchemyStudentRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyVehicleRepository,
    SqlAlchemyWaitlistRepository,
)

# Define esquema Bearer para Swagger e segurança das rotas.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login')

# Tipo anotado para facilitar leitura das funções de DI.
DBSession = Annotated[Session, Depends(get_db_session)]


def get_auth_service(db: DBSession) -> AuthService:
    """Monta serviço de autenticação para o request atual."""
    return AuthService(SqlAlchemyUserRepository(db))


def get_user_service(db: DBSession) -> UserService:
    """Monta serviço de gestão de usuários para o request atual."""
    return UserService(
        users=SqlAlchemyUserRepository(db),
        instructors=SqlAlchemyInstructorRepository(db),
    )


def get_registry_service(db: DBSession) -> RegistryService:
    """Monta serviço de cadastros para o request atual."""
    return RegistryService(
        students=SqlAlchemyStudentRepository(db),
        instructors=SqlAlchemyInstructorRepository(db),
        vehicles=SqlAlchemyVehicleRepository(db),
        settings=SqlAlchemySettingsRepository(db),
    )


def get_lesson_service(db: DBSession) -> LessonService:
    """Monta serviço de aulas para o request atual."""
    return LessonService(
        lessons=SqlAlchemyLessonRepository(db),
        students=SqlAlchemyStudentRepository(db),
        instructors=SqlAlchemyInstructorRepository(db),
        vehicles=SqlAlchemyVehicleRepository(db),
        settings=SqlAlchemySettingsRepository(db),
    )


def get_waitlist_service(db: DBSession) -> WaitlistService:
    """Monta serviço de lista de espera para o request atual."""
    return WaitlistService(
        waitlist=SqlAlchemyWaitlistRepository(db),
        lessons=SqlAlchemyLessonRepository(db),
        students=SqlAlchemyStudentRepository(db),
    )


def get_report_service(db: DBSession) -> ReportService:
    """Monta serviço de relatórios para o request atual."""
    return ReportService(
        students=SqlAlchemyStudentRepository(db),
        instructors=SqlAlchemyInstructorRepository(db),
        lessons=SqlAlchemyLessonRepository(db),
    )


def get_settings_service(db: DBSession) -> SettingsService:
    """Monta serviço de configurações do sistema."""
    return SettingsService(SqlAlchemySettingsRepository(db))


def get_audit_repo(db: DBSession) -> AuditRepository:
    """Monta repositorio de auditoria."""
    return AuditRepository(db)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db_session)) -> User:
    """Lê token JWT, valida e retorna usuário logado."""
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise AppError('Token inválido', status_code=401) from None
    username = payload.get('sub')
    role = payload.get('role')
    if not username or not role:
        raise AppError('Token inválido', status_code=401)

    user = SqlAlchemyUserRepository(db).get_by_username(username)
    if not user:
        raise AppError('Usuário não encontrado', status_code=401)
    if not user.active:
        raise AppError('Usuário inativo', status_code=403)
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Permite acesso somente para perfil admin."""
    if user.role != UserRole.ADMIN:
        raise AppError('Acesso restrito ao administrador', status_code=403)
    return user


def require_instructor_or_admin(user: User = Depends(get_current_user)) -> User:
    """Permite acesso para admin ou instrutor."""
    if user.role not in {UserRole.ADMIN, UserRole.INSTRUCTOR}:
        raise AppError('Acesso não permitido', status_code=403)
    return user
