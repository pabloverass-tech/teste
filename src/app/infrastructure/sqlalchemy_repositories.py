"""Implementações concretas dos repositórios usando SQLAlchemy.

Cada classe abaixo conversa com tabelas do banco e converte dados
entre modelo ORM e entidade de domínio.
"""

from __future__ import annotations

from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import Instructor, Lesson, Student, User, Vehicle, WaitlistEntry
from app.infrastructure.models import (
    InstructorModel,
    LessonModel,
    StudentModel,
    UserModel,
    VehicleModel,
    WaitlistEntryModel,
)


# -----------------------------
# Funções de conversão (ORM -> Entidade)
# -----------------------------

def _to_user(model: UserModel) -> User:
    return User(
        username=model.username,
        password_hash=model.password_hash,
        role=model.role,
        instructor_id=model.instructor_id,
        active=model.active,
    )


def _to_student(model: StudentModel) -> Student:
    return Student(
        id=model.id,
        full_name=model.full_name,
        cpf=model.cpf,
        phone=model.phone,
        category=model.category,
        renach=model.renach,
        contracted_lessons=model.contracted_lessons,
        lesson_balance=model.lesson_balance,
    )


def _to_instructor(model: InstructorModel) -> Instructor:
    return Instructor(
        id=model.id,
        full_name=model.full_name,
        cpf=model.cpf,
        vehicle_type=model.vehicle_type,
        daily_limit=model.daily_limit,
        active=model.active,
    )


def _to_vehicle(model: VehicleModel) -> Vehicle:
    return Vehicle(
        id=model.id,
        plate=model.plate,
        vehicle_type=model.vehicle_type,
        category=model.category,
        active=model.active,
    )


def _to_lesson(model: LessonModel) -> Lesson:
    return Lesson(
        id=model.id,
        instructor_id=model.instructor_id,
        student_id=model.student_id,
        vehicle_id=model.vehicle_id,
        lesson_date=model.lesson_date,
        start_time=model.start_time,
        end_time=model.end_time,
        status=model.status,
        facial_start_ok=model.facial_start_ok,
        facial_end_ok=model.facial_end_ok,
        gps_start_ok=model.gps_start_ok,
        gps_end_ok=model.gps_end_ok,
        gps_points_count=model.gps_points_count,
        debited=model.debited,
        replaced_from_lesson_id=model.replaced_from_lesson_id,
    )


def _to_waitlist(model: WaitlistEntryModel) -> WaitlistEntry:
    return WaitlistEntry(
        id=model.id,
        student_id=model.student_id,
        desired_lessons=model.desired_lessons,
        created_at=model.created_at,
    )


class SqlAlchemyUserRepository:
    """Repositório de usuários."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_username(self, username: str) -> User | None:
        model = self.session.get(UserModel, username)
        return _to_user(model) if model else None

    def list_all(self) -> list[User]:
        rows = self.session.execute(select(UserModel).order_by(UserModel.username)).scalars().all()
        return [_to_user(row) for row in rows]

    def create(self, user: User) -> User:
        if self.session.get(UserModel, user.username):
            raise ValueError('User already exists')
        model = UserModel(
            username=user.username,
            password_hash=user.password_hash,
            role=user.role,
            instructor_id=user.instructor_id,
            active=user.active,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_user(model)

    def update(self, user: User) -> User:
        model = self.session.get(UserModel, user.username)
        if not model:
            raise ValueError('User not found')
        model.password_hash = user.password_hash
        model.role = user.role
        model.instructor_id = user.instructor_id
        model.active = user.active
        self.session.commit()
        self.session.refresh(model)
        return _to_user(model)

    def delete(self, username: str) -> None:
        model = self.session.get(UserModel, username)
        if not model:
            raise ValueError('User not found')
        self.session.delete(model)
        self.session.commit()

    def upsert(self, user: User) -> None:
        """Cria ou atualiza usuário pelo username."""
        existing = self.session.get(UserModel, user.username)
        if existing:
            existing.password_hash = user.password_hash
            existing.role = user.role
            existing.instructor_id = user.instructor_id
            existing.active = user.active
        else:
            self.session.add(
                UserModel(
                    username=user.username,
                    password_hash=user.password_hash,
                    role=user.role,
                    instructor_id=user.instructor_id,
                    active=user.active,
                )
            )
        self.session.commit()


class SqlAlchemyStudentRepository:
    """Repositório de alunos."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, student: Student) -> Student:
        model = StudentModel(
            id=student.id,
            full_name=student.full_name,
            cpf=student.cpf,
            phone=student.phone,
            category=student.category,
            renach=student.renach,
            contracted_lessons=student.contracted_lessons,
            lesson_balance=student.lesson_balance,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_student(model)

    def get(self, student_id: UUID) -> Student | None:
        model = self.session.get(StudentModel, student_id)
        return _to_student(model) if model else None

    def list_all(self) -> list[Student]:
        rows = self.session.execute(select(StudentModel).order_by(StudentModel.full_name)).scalars().all()
        return [_to_student(row) for row in rows]

    def update(self, student: Student) -> Student:
        model = self.session.get(StudentModel, student.id)
        if not model:
            raise ValueError('Student not found')
        model.full_name = student.full_name
        model.cpf = student.cpf
        model.phone = student.phone
        model.category = student.category
        model.renach = student.renach
        model.contracted_lessons = student.contracted_lessons
        model.lesson_balance = student.lesson_balance
        self.session.commit()
        self.session.refresh(model)
        return _to_student(model)

    def delete(self, student_id: UUID) -> None:
        model = self.session.get(StudentModel, student_id)
        if not model:
            raise ValueError('Student not found')
        self.session.delete(model)
        self.session.commit()


class SqlAlchemyInstructorRepository:
    """Repositório de instrutores."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, instructor: Instructor) -> Instructor:
        model = InstructorModel(
            id=instructor.id,
            full_name=instructor.full_name,
            cpf=instructor.cpf,
            vehicle_type=instructor.vehicle_type,
            daily_limit=instructor.daily_limit,
            active=instructor.active,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_instructor(model)

    def get(self, instructor_id: UUID) -> Instructor | None:
        model = self.session.get(InstructorModel, instructor_id)
        return _to_instructor(model) if model else None

    def list_all(self) -> list[Instructor]:
        rows = self.session.execute(select(InstructorModel).order_by(InstructorModel.full_name)).scalars().all()
        return [_to_instructor(row) for row in rows]

    def update(self, instructor: Instructor) -> Instructor:
        model = self.session.get(InstructorModel, instructor.id)
        if not model:
            raise ValueError('Instructor not found')
        model.full_name = instructor.full_name
        model.cpf = instructor.cpf
        model.vehicle_type = instructor.vehicle_type
        model.daily_limit = instructor.daily_limit
        model.active = instructor.active
        self.session.commit()
        self.session.refresh(model)
        return _to_instructor(model)

    def delete(self, instructor_id: UUID) -> None:
        model = self.session.get(InstructorModel, instructor_id)
        if not model:
            raise ValueError('Instructor not found')
        self.session.delete(model)
        self.session.commit()


class SqlAlchemyVehicleRepository:
    """Repositório de veículos."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, vehicle: Vehicle) -> Vehicle:
        model = VehicleModel(
            id=vehicle.id,
            plate=vehicle.plate,
            vehicle_type=vehicle.vehicle_type,
            category=vehicle.category,
            active=vehicle.active,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_vehicle(model)

    def get(self, vehicle_id: UUID) -> Vehicle | None:
        model = self.session.get(VehicleModel, vehicle_id)
        return _to_vehicle(model) if model else None

    def list_all(self) -> list[Vehicle]:
        rows = self.session.execute(select(VehicleModel).order_by(VehicleModel.plate)).scalars().all()
        return [_to_vehicle(row) for row in rows]

    def update(self, vehicle: Vehicle) -> Vehicle:
        model = self.session.get(VehicleModel, vehicle.id)
        if not model:
            raise ValueError('Vehicle not found')
        model.plate = vehicle.plate
        model.vehicle_type = vehicle.vehicle_type
        model.category = vehicle.category
        model.active = vehicle.active
        self.session.commit()
        self.session.refresh(model)
        return _to_vehicle(model)

    def delete(self, vehicle_id: UUID) -> None:
        model = self.session.get(VehicleModel, vehicle_id)
        if not model:
            raise ValueError('Vehicle not found')
        self.session.delete(model)
        self.session.commit()


class SqlAlchemyLessonRepository:
    """Repositório de aulas."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, lesson: Lesson) -> Lesson:
        model = LessonModel(
            id=lesson.id,
            instructor_id=lesson.instructor_id,
            student_id=lesson.student_id,
            vehicle_id=lesson.vehicle_id,
            lesson_date=lesson.lesson_date,
            start_time=lesson.start_time,
            end_time=lesson.end_time,
            status=lesson.status,
            facial_start_ok=lesson.facial_start_ok,
            facial_end_ok=lesson.facial_end_ok,
            gps_start_ok=lesson.gps_start_ok,
            gps_end_ok=lesson.gps_end_ok,
            gps_points_count=lesson.gps_points_count,
            debited=lesson.debited,
            replaced_from_lesson_id=lesson.replaced_from_lesson_id,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_lesson(model)

    def get(self, lesson_id: UUID) -> Lesson | None:
        model = self.session.get(LessonModel, lesson_id)
        return _to_lesson(model) if model else None

    def list_all(self) -> list[Lesson]:
        rows = self.session.execute(select(LessonModel).order_by(LessonModel.start_time.desc())).scalars().all()
        return [_to_lesson(row) for row in rows]

    def list_by_instructor(self, instructor_id: UUID) -> list[Lesson]:
        rows = (
            self.session.execute(
                select(LessonModel)
                .where(LessonModel.instructor_id == instructor_id)
                .order_by(LessonModel.start_time.desc())
            )
            .scalars()
            .all()
        )
        return [_to_lesson(row) for row in rows]

    def list_by_instructor_and_date(self, instructor_id: UUID, lesson_date: date) -> list[Lesson]:
        rows = (
            self.session.execute(
                select(LessonModel).where(
                    LessonModel.instructor_id == instructor_id,
                    LessonModel.lesson_date == lesson_date,
                )
            )
            .scalars()
            .all()
        )
        return [_to_lesson(row) for row in rows]

    def update(self, lesson: Lesson) -> Lesson:
        model = self.session.get(LessonModel, lesson.id)
        if not model:
            raise ValueError('Lesson not found')
        model.instructor_id = lesson.instructor_id
        model.student_id = lesson.student_id
        model.vehicle_id = lesson.vehicle_id
        model.lesson_date = lesson.lesson_date
        model.start_time = lesson.start_time
        model.end_time = lesson.end_time
        model.status = lesson.status
        model.facial_start_ok = lesson.facial_start_ok
        model.facial_end_ok = lesson.facial_end_ok
        model.gps_start_ok = lesson.gps_start_ok
        model.gps_end_ok = lesson.gps_end_ok
        model.gps_points_count = lesson.gps_points_count
        model.debited = lesson.debited
        model.replaced_from_lesson_id = lesson.replaced_from_lesson_id
        self.session.commit()
        self.session.refresh(model)
        return _to_lesson(model)

    def delete(self, lesson_id: UUID) -> None:
        model = self.session.get(LessonModel, lesson_id)
        if not model:
            raise ValueError('Lesson not found')
        self.session.delete(model)
        self.session.commit()


class SqlAlchemyWaitlistRepository:
    """Repositório da lista de espera."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, entry: WaitlistEntry) -> WaitlistEntry:
        model = WaitlistEntryModel(
            id=entry.id,
            student_id=entry.student_id,
            desired_lessons=entry.desired_lessons,
            created_at=entry.created_at,
        )
        self.session.add(model)
        self.session.commit()
        self.session.refresh(model)
        return _to_waitlist(model)

    def list_all(self) -> list[WaitlistEntry]:
        rows = self.session.execute(select(WaitlistEntryModel).order_by(WaitlistEntryModel.created_at)).scalars().all()
        return [_to_waitlist(row) for row in rows]

    def remove(self, entry_id: UUID) -> None:
        model = self.session.get(WaitlistEntryModel, entry_id)
        if model:
            self.session.delete(model)
            self.session.commit()
