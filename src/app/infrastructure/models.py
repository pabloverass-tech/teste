"""Modelos ORM (SQLAlchemy) mapeados para tabelas do banco."""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint, JSON
from sqlalchemy import Uuid as SAUuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.domain.enums import Category, LessonStatus, UserRole, VehicleType


class Base(DeclarativeBase):
    """Classe base de todos os modelos ORM."""


class UserModel(Base):
    """Tabela de usuários do sistema."""

    __tablename__ = 'users'

    username: Mapped[str] = mapped_column(String(60), primary_key=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, name='user_role'), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    instructor_id: Mapped[uuid.UUID | None] = mapped_column(
        SAUuid(as_uuid=True), ForeignKey('instructors.id', ondelete='SET NULL'), nullable=True
    )


class StudentModel(Base):
    """Tabela de alunos."""

    __tablename__ = 'students'

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    cpf: Mapped[str] = mapped_column(String(14), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(25), nullable=False)
    category: Mapped[Category] = mapped_column(Enum(Category, name='category_enum'), nullable=False)
    renach: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    contracted_lessons: Mapped[int] = mapped_column(Integer, nullable=False)
    lesson_balance: Mapped[int] = mapped_column(Integer, nullable=False)


class InstructorModel(Base):
    """Tabela de instrutores."""

    __tablename__ = 'instructors'

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    full_name: Mapped[str] = mapped_column(String(180), nullable=False)
    cpf: Mapped[str] = mapped_column(String(14), unique=True, nullable=False)
    vehicle_type: Mapped[VehicleType] = mapped_column(Enum(VehicleType, name='vehicle_type_enum'), nullable=False)
    daily_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class VehicleModel(Base):
    """Tabela de veículos."""

    __tablename__ = 'vehicles'

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    plate: Mapped[str] = mapped_column(String(16), unique=True, nullable=False)
    vehicle_type: Mapped[VehicleType] = mapped_column(Enum(VehicleType, name='vehicle_type_enum'), nullable=False)
    category: Mapped[Category] = mapped_column(Enum(Category, name='category_enum'), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class WaitlistEntryModel(Base):
    """Tabela da fila de espera."""

    __tablename__ = 'waitlist_entries'

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), ForeignKey('students.id', ondelete='CASCADE'))
    desired_lessons: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class LessonModel(Base):
    """Tabela de aulas práticas."""

    __tablename__ = 'lessons'
    __table_args__ = (
        # Evita duas aulas para o mesmo instrutor no mesmo horário.
        UniqueConstraint('instructor_id', 'start_time', name='uq_instructor_start_time'),
    )

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    instructor_id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), ForeignKey('instructors.id', ondelete='RESTRICT'))
    student_id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), ForeignKey('students.id', ondelete='RESTRICT'))
    vehicle_id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), ForeignKey('vehicles.id', ondelete='RESTRICT'))
    lesson_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[LessonStatus] = mapped_column(
        Enum(LessonStatus, name='lesson_status_enum'), nullable=False, default=LessonStatus.SCHEDULED
    )
    facial_start_ok: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    facial_end_ok: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    gps_start_ok: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    gps_end_ok: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    gps_points_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    debited: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    replaced_from_lesson_id: Mapped[uuid.UUID | None] = mapped_column(
        SAUuid(as_uuid=True), ForeignKey('lessons.id', ondelete='SET NULL'), nullable=True
    )


class AuditLogModel(Base):
    """Tabela de auditoria de acoes administrativas."""

    __tablename__ = 'audit_logs'

    id: Mapped[uuid.UUID] = mapped_column(SAUuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor: Mapped[str] = mapped_column(String(60), nullable=False)
    action: Mapped[str] = mapped_column(String(40), nullable=False)
    resource: Mapped[str] = mapped_column(String(60), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(60), nullable=False)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )


class AppSettingModel(Base):
    """Tabela de configuracoes do sistema."""

    __tablename__ = 'app_settings'

    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[str] = mapped_column(String(120), nullable=False)
