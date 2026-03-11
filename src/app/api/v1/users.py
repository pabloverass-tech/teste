"""Endpoints de gestão de usuários."""

from uuid import UUID

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user, get_user_service, require_admin
from app.api.v1.schemas import UserCreateIn, UserOut, UserPasswordIn, UserSelfPasswordIn, UserUpdateIn
from app.application.services import UserService
from app.domain.entities import User
from app.domain.enums import UserRole

router = APIRouter(prefix='/users', tags=['Users'])


@router.get(
    '/',
    response_model=list[UserOut],
    dependencies=[Depends(require_admin)],
    summary='Listar usuários',
    description='Retorna lista de usuários cadastrados (somente admin).',
)
def list_users(
    role: UserRole | None = None,
    active: bool | None = None,
    instructor_id: UUID | None = None,
    service: UserService = Depends(get_user_service),
) -> list[UserOut]:
    users = service.list_users(role=role, active=active, instructor_id=instructor_id)
    return [
        UserOut(username=user.username, role=user.role, instructor_id=user.instructor_id, active=user.active)
        for user in users
    ]


@router.post(
    '/',
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
    summary='Criar usuário',
    description='Cria usuário admin ou instrutor e retorna os dados básicos.',
)
def create_user(payload: UserCreateIn, service: UserService = Depends(get_user_service)) -> UserOut:
    user = service.create_user(
        username=payload.username,
        password=payload.password,
        role=payload.role,
        instructor_id=payload.instructor_id,
        active=payload.active,
    )
    return UserOut(username=user.username, role=user.role, instructor_id=user.instructor_id, active=user.active)


@router.patch(
    '/{username}/password',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary='Atualizar senha',
    description='Atualiza senha de um usuário (somente admin).',
)
def update_password(
    username: str,
    payload: UserPasswordIn,
    service: UserService = Depends(get_user_service),
) -> None:
    service.update_password(username=username, password=payload.password)


@router.patch(
    '/{username}',
    response_model=UserOut,
    dependencies=[Depends(require_admin)],
    summary='Atualizar usuário',
    description='Atualiza perfil ou vínculo de instrutor (somente admin).',
)
def update_user(
    username: str,
    payload: UserUpdateIn,
    service: UserService = Depends(get_user_service),
) -> UserOut:
    user = service.update_user(
        username=username,
        role=payload.role,
        instructor_id=payload.instructor_id,
        active=payload.active,
    )
    return UserOut(username=user.username, role=user.role, instructor_id=user.instructor_id, active=user.active)


@router.delete(
    '/{username}',
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
    summary='Remover usuário',
    description='Remove usuário do sistema (somente admin).',
)
def delete_user(username: str, service: UserService = Depends(get_user_service)) -> None:
    service.delete_user(username)


@router.patch(
    '/me/password',
    status_code=status.HTTP_204_NO_CONTENT,
    summary='Trocar minha senha',
    description='Permite ao usuário autenticado trocar a própria senha.',
)
def change_my_password(
    payload: UserSelfPasswordIn,
    current_user: User = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> None:
    service.change_own_password(
        username=current_user.username,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
