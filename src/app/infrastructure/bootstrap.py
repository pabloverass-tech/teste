"""Rotinas de bootstrap inicial da aplicação."""

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.domain.entities import Instructor, User
from app.domain.enums import UserRole, VehicleType
from app.infrastructure.models import InstructorModel
from app.infrastructure.sqlalchemy_repositories import SqlAlchemyInstructorRepository, SqlAlchemyUserRepository


def seed_default_users(session: Session) -> None:
    """Garante usuários padrão (`admin` e `instrutor`) para primeiro acesso."""
    users = SqlAlchemyUserRepository(session)
    instructors = SqlAlchemyInstructorRepository(session)

    try:
        instructor_user = users.get_by_username('instrutor')
        admin_user = users.get_by_username('admin')

        # Se ambos já existem corretamente, não faz nada.
        if instructor_user and instructor_user.instructor_id and admin_user:
            return

        # Reaproveita instrutor demo existente por CPF fixo.
        instructor_model = session.execute(
            select(InstructorModel).where(InstructorModel.cpf == '00000000000')
        ).scalar_one_or_none()

        if instructor_model:
            demo_instructor_id = instructor_model.id
        else:
            demo_instructor = instructors.create(
                Instructor(full_name='Instrutor Demo', cpf='00000000000', vehicle_type=VehicleType.CAR)
            )
            demo_instructor_id = demo_instructor.id

        if not admin_user:
            users.upsert(User(username='admin', password_hash=hash_password('admin123'), role=UserRole.ADMIN))

        users.upsert(
            User(
                username='instrutor',
                password_hash=hash_password('instrutor123'),
                role=UserRole.INSTRUCTOR,
                instructor_id=demo_instructor_id,
            )
        )
    except SQLAlchemyError:
        # Em erro de banco, desfaz transação aberta.
        session.rollback()
        raise
