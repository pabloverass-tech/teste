"""Testes unitários focados em regra de negócio da aula."""

from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from app.application.exceptions import AppError
from app.application.services import LessonService
from app.domain.entities import Instructor, Lesson, Student, Vehicle
from app.domain.enums import Category, LessonStatus, VehicleType


class StudentRepo:
    """Stub simples de repositório de aluno para testes unitários."""

    def __init__(self, student: Student) -> None:
        self.student = student

    def get(self, _):
        return self.student

    def update(self, student: Student):
        self.student = student
        return student


class InstructorRepo:
    """Stub simples de repositório de instrutor."""

    def __init__(self, instructor: Instructor) -> None:
        self.instructor = instructor

    def get(self, _):
        return self.instructor


class VehicleRepo:
    """Stub simples de repositório de veículo."""

    def __init__(self, vehicle: Vehicle) -> None:
        self.vehicle = vehicle

    def get(self, _):
        return self.vehicle


class LessonRepo:
    """Stub em memória para operações de aula."""

    def __init__(self) -> None:
        self.data: dict = {}

    def create(self, lesson: Lesson):
        self.data[lesson.id] = lesson
        return lesson

    def get(self, lesson_id):
        return self.data.get(lesson_id)

    def list_all(self):
        return list(self.data.values())

    def list_by_instructor_and_date(self, instructor_id, lesson_date):
        return [
            lesson
            for lesson in self.data.values()
            if lesson.instructor_id == instructor_id and lesson.lesson_date == lesson_date
        ]

    def update(self, lesson):
        self.data[lesson.id] = lesson
        return lesson


class SettingsRepo:
    """Stub simples para configuracoes do sistema."""

    def get(self, _):
        return None

    def set(self, *_):
        return None

    def list_all(self):
        return {}


@pytest.mark.unit
def test_schedule_blocks_interval_time() -> None:
    """Deve impedir agendamento no intervalo 12h-14h."""
    student = Student(
        id=uuid4(),
        full_name='Aluno A',
        cpf='11111111111',
        phone='999999999',
        category=Category.B,
        renach='REN1',
        contracted_lessons=20,
        lesson_balance=20,
    )
    instructor = Instructor(id=uuid4(), full_name='Instrutor', cpf='22222222222', vehicle_type=VehicleType.CAR)
    vehicle = Vehicle(id=uuid4(), plate='AAA1234', vehicle_type=VehicleType.CAR, category=Category.B)

    lessons = LessonRepo()
    service = LessonService(
        lessons,
        StudentRepo(student),
        InstructorRepo(instructor),
        VehicleRepo(vehicle),
        SettingsRepo(),
    )

    start = datetime(2026, 3, 10, 12, 10)
    lesson = Lesson(
        id=uuid4(),
        instructor_id=instructor.id,
        student_id=student.id,
        vehicle_id=vehicle.id,
        lesson_date=start.date(),
        start_time=start,
        end_time=start + timedelta(minutes=50),
    )

    with pytest.raises(AppError, match='intervalo obrigatório'):
        service.schedule_lesson(lesson)


@pytest.mark.unit
def test_finish_lesson_debits_only_when_validated() -> None:
    """Deve debitar 1 aula do saldo quando aula é totalmente validada."""
    student = Student(
        id=uuid4(),
        full_name='Aluno B',
        cpf='33333333333',
        phone='888888888',
        category=Category.B,
        renach='REN2',
        contracted_lessons=10,
        lesson_balance=10,
    )
    instructor = Instructor(id=uuid4(), full_name='Instrutor', cpf='44444444444', vehicle_type=VehicleType.CAR)
    vehicle = Vehicle(id=uuid4(), plate='BBB1234', vehicle_type=VehicleType.CAR, category=Category.B)

    lessons = LessonRepo()
    service = LessonService(
        lessons,
        StudentRepo(student),
        InstructorRepo(instructor),
        VehicleRepo(vehicle),
        SettingsRepo(),
    )

    start = datetime(2026, 3, 10, 9, 0)
    lesson = Lesson(
        id=uuid4(),
        instructor_id=instructor.id,
        student_id=student.id,
        vehicle_id=vehicle.id,
        lesson_date=start.date(),
        start_time=start,
        end_time=start + timedelta(minutes=50),
    )
    service.schedule_lesson(lesson)

    # Fluxo completo válido: início -> GPS -> fim.
    service.start_lesson(lesson.id, facial_ok=True, gps_ok=True)
    service.add_gps_point(lesson.id)
    finished = service.finish_lesson(lesson.id, facial_ok=True, gps_ok=True)

    assert finished.status == LessonStatus.FINISHED
    assert service.students.get(student.id).lesson_balance == 9
