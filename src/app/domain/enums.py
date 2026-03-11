"""Enums do domínio.

Enums padronizam valores permitidos e evitam strings soltas no código.
"""

from enum import Enum


class UserRole(str, Enum):
    """Papéis de acesso do sistema."""

    ADMIN = 'admin'
    INSTRUCTOR = 'instructor'


class Category(str, Enum):
    """Categoria de habilitação/aula."""

    A = 'A'
    B = 'B'
    AB = 'AB'
    D = 'D'


class VehicleType(str, Enum):
    """Tipo operacional do veículo."""

    CAR = 'carro'
    MOTORCYCLE = 'moto'
    BUS = 'onibus'


class LessonStatus(str, Enum):
    """Estados possíveis de uma aula."""

    SCHEDULED = 'agendada'
    IN_PROGRESS = 'em_andamento'
    FINISHED = 'finalizada'
    PENDING = 'pendente'


class FacialStage(str, Enum):
    """Momento da validação facial."""

    START = 'inicio'
    END = 'fim'
