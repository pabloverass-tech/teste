"""Entidades do domínio (núcleo do negócio).

Aqui ficam os objetos principais usados nas regras da autoescola.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from uuid import UUID, uuid4

from app.domain.enums import Category, LessonStatus, UserRole, VehicleType


@dataclass(slots=True)
class User:
    """Usuário do sistema para autenticação/autorização."""

    username: str
    password_hash: str
    role: UserRole
    instructor_id: UUID | None = None
    active: bool = True


@dataclass(slots=True)
class Student:
    """Aluno cadastrado na autoescola."""

    full_name: str
    cpf: str
    phone: str
    category: Category
    renach: str
    contracted_lessons: int
    lesson_balance: int
    id: UUID = field(default_factory=uuid4)


@dataclass(slots=True)
class Instructor:
    """Instrutor de aula prática."""

    full_name: str
    cpf: str
    vehicle_type: VehicleType
    daily_limit: int = 10
    active: bool = True
    id: UUID = field(default_factory=uuid4)


@dataclass(slots=True)
class Vehicle:
    """Veículo disponível para aula."""

    plate: str
    vehicle_type: VehicleType
    category: Category
    active: bool = True
    id: UUID = field(default_factory=uuid4)


@dataclass(slots=True)
class WaitlistEntry:
    """Registro de aluno aguardando vaga."""

    student_id: UUID
    desired_lessons: int
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(slots=True)
class Lesson:
    """Aula prática agendada/realizada."""

    instructor_id: UUID
    student_id: UUID
    vehicle_id: UUID
    lesson_date: date
    start_time: datetime
    end_time: datetime
    status: LessonStatus = LessonStatus.SCHEDULED
    facial_start_ok: bool = False
    facial_end_ok: bool = False
    gps_start_ok: bool = False
    gps_end_ok: bool = False
    gps_points_count: int = 0
    debited: bool = False
    replaced_from_lesson_id: UUID | None = None
    id: UUID = field(default_factory=uuid4)

    @property
    def is_validated(self) -> bool:
        """Aula validada requer facial no início e no fim."""
        return self.facial_start_ok and self.facial_end_ok

    @property
    def has_valid_gps(self) -> bool:
        """GPS válido requer início, fim e ao menos 1 ponto intermediário."""
        return self.gps_start_ok and self.gps_end_ok and self.gps_points_count > 0
