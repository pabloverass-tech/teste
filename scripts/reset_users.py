"""Reseta usuários padrão de desenvolvimento.

Uso:
  source .venv/bin/activate
  python scripts/reset_users.py
"""

from app.core.security import hash_password
from app.domain.entities import Instructor, User
from app.domain.enums import UserRole, VehicleType
from app.infrastructure.db import SessionLocal
from app.infrastructure.sqlalchemy_repositories import SqlAlchemyInstructorRepository, SqlAlchemyUserRepository


def main() -> None:
    with SessionLocal() as session:
        users = SqlAlchemyUserRepository(session)
        instructors = SqlAlchemyInstructorRepository(session)

        # Garante instrutor vinculado para login de instrutor.
        existing_instrutor_user = users.get_by_username('instrutor')
        instructor_id = existing_instrutor_user.instructor_id if existing_instrutor_user else None

        if not instructor_id:
            demo = instructors.create(
                Instructor(full_name='Instrutor Demo', cpf='00000000000', vehicle_type=VehicleType.CAR)
            )
            instructor_id = demo.id

        # Upsert força senha conhecida para ambiente local.
        users.upsert(User(username='admin', password_hash=hash_password('admin123'), role=UserRole.ADMIN))
        users.upsert(
            User(
                username='instrutor',
                password_hash=hash_password('instrutor123'),
                role=UserRole.INSTRUCTOR,
                instructor_id=instructor_id,
            )
        )

    print('Usuários resetados com sucesso: admin/admin123 e instrutor/instrutor123')


if __name__ == '__main__':
    main()
