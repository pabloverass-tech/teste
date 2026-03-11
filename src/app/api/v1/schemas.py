"""Schemas Pydantic usados nas entradas e saídas da API.

Esses modelos validam os dados e também geram o contrato do Swagger.
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums import Category, LessonStatus, UserRole, VehicleType


class BaseIn(BaseModel):
    """Base para inputs: remove espaços extras e valida campos."""

    model_config = ConfigDict(str_strip_whitespace=True)


class TokenOut(BaseModel):
    """Resposta de login com token JWT."""

    access_token: str
    token_type: str = 'bearer'


class LoginIn(BaseIn):
    """Payload de login."""

    username: str = Field(min_length=3, max_length=60)
    password: str = Field(min_length=6, max_length=72)


class UserOut(BaseModel):
    """Dados do usuário autenticado."""

    username: str
    role: UserRole
    instructor_id: UUID | None = None
    active: bool = True


class UserCreateIn(BaseIn):
    """Entrada para criação de usuário."""

    username: str = Field(min_length=3, max_length=60)
    password: str = Field(min_length=6, max_length=72)
    role: UserRole
    instructor_id: UUID | None = None
    active: bool = True


class UserUpdateIn(BaseIn):
    """Entrada para atualização de usuário."""

    role: UserRole | None = None
    instructor_id: UUID | None = None
    active: bool | None = None


class UserPasswordIn(BaseIn):
    """Entrada para atualização de senha."""

    password: str = Field(min_length=6, max_length=72)


class UserSelfPasswordIn(BaseIn):
    """Entrada para troca de senha pelo próprio usuário."""

    current_password: str = Field(min_length=6, max_length=72)
    new_password: str = Field(min_length=6, max_length=72)


class StudentCreate(BaseIn):
    """Entrada para criar aluno."""

    full_name: str = Field(min_length=3, max_length=180)
    cpf: str = Field(min_length=11, max_length=14)
    phone: str = Field(min_length=8, max_length=25)
    category: Category
    renach: str = Field(min_length=5, max_length=20)
    contracted_lessons: int = Field(ge=1)


class StudentUpdate(BaseIn):
    """Entrada para atualizar aluno."""

    full_name: str = Field(min_length=3, max_length=180)
    cpf: str = Field(min_length=11, max_length=14)
    phone: str = Field(min_length=8, max_length=25)
    category: Category
    renach: str = Field(min_length=5, max_length=20)
    contracted_lessons: int = Field(ge=1)
    lesson_balance: int = Field(ge=0)


class StudentOut(BaseModel):
    """Saída de aluno."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    cpf: str
    phone: str
    category: Category
    renach: str
    contracted_lessons: int
    lesson_balance: int


class InstructorCreate(BaseIn):
    """Entrada para criar instrutor."""

    full_name: str = Field(min_length=3, max_length=180)
    cpf: str = Field(min_length=11, max_length=14)
    vehicle_type: VehicleType
    daily_limit: int = Field(default=10, ge=1, le=10)


class InstructorUpdate(BaseIn):
    """Entrada para atualizar instrutor."""

    full_name: str = Field(min_length=3, max_length=180)
    cpf: str = Field(min_length=11, max_length=14)
    vehicle_type: VehicleType
    daily_limit: int = Field(default=10, ge=1, le=10)
    active: bool = True


class InstructorOut(BaseModel):
    """Saída de instrutor."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    cpf: str
    vehicle_type: VehicleType
    daily_limit: int
    active: bool


class VehicleCreate(BaseIn):
    """Entrada para criar veículo."""

    plate: str = Field(min_length=5, max_length=16)
    vehicle_type: VehicleType
    category: Category


class VehicleUpdate(BaseIn):
    """Entrada para atualizar veículo."""

    plate: str = Field(min_length=5, max_length=16)
    vehicle_type: VehicleType
    category: Category
    active: bool = True


class VehicleOut(BaseModel):
    """Saída de veículo."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    plate: str
    vehicle_type: VehicleType
    category: Category
    active: bool


class LessonCreate(BaseIn):
    """Entrada para agendar aula."""

    instructor_id: UUID
    student_id: UUID
    vehicle_id: UUID
    start_time: datetime


class LessonReschedule(BaseIn):
    """Entrada para reagendar aula."""

    start_time: datetime


class LessonOut(BaseModel):
    """Saída de aula."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    instructor_id: UUID
    student_id: UUID
    vehicle_id: UUID
    lesson_date: date
    start_time: datetime
    end_time: datetime
    status: LessonStatus
    facial_start_ok: bool
    facial_end_ok: bool
    gps_start_ok: bool
    gps_end_ok: bool
    gps_points_count: int
    debited: bool
    replaced_from_lesson_id: UUID | None


class FacialCheckIn(BaseIn):
    """Entrada para confirmação facial."""

    success: bool


class GpsPointIn(BaseIn):
    """Entrada de um ponto GPS."""

    lat: float
    lng: float


class WaitlistCreate(BaseIn):
    """Entrada para lista de espera."""

    student_id: UUID
    desired_lessons: int = Field(ge=1)


class WaitlistOut(BaseModel):
    """Saída de lista de espera."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    student_id: UUID
    desired_lessons: int
    created_at: datetime


class DashboardOut(BaseModel):
    """Resumo diário da operação."""

    total_lessons_today: int
    finished_today: int
    pending_today: int
    active_instructors: int


class StudentReportOut(BaseModel):
    """Relatório de aluno."""

    student_id: UUID
    full_name: str
    contracted_lessons: int
    lesson_balance: int
    total_validated_lessons: int


class InstructorReportOut(BaseModel):
    """Relatório de instrutor."""

    instructor_id: UUID
    full_name: str
    total_lessons: int
    validated_lessons: int
    pending_lessons: int
