"""Endpoints de agenda e execução das aulas práticas."""

from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_lesson_service, require_admin, require_instructor_or_admin
from app.api.v1.schemas import FacialCheckIn, GpsPointIn, LessonCreate, LessonOut, LessonReschedule
from app.application.exceptions import AppError
from app.application.services import LessonService
from app.domain.entities import Lesson, User
from app.domain.enums import UserRole

router = APIRouter(prefix='/lessons', tags=['Agenda'])


@router.post(
    '',
    response_model=LessonOut,
    dependencies=[Depends(require_instructor_or_admin)],
    summary='Agendar aula prática',
    description='Cria aula de 50 minutos, valida janela de horário e limite diário por instrutor.',
)
def schedule_lesson(
    data: LessonCreate,
    user: User = Depends(get_current_user),
    lesson_service: LessonService = Depends(get_lesson_service),
) -> LessonOut:
    """Agenda nova aula respeitando regras de horário e perfil."""
    # Instrutor só pode agir sobre sua própria agenda.
    if user.role == UserRole.INSTRUCTOR and user.instructor_id != data.instructor_id:
        raise AppError('Instrutor só pode agendar para si mesmo', status_code=403)

    lesson = lesson_service.schedule_lesson(
        Lesson(
            instructor_id=data.instructor_id,
            student_id=data.student_id,
            vehicle_id=data.vehicle_id,
            lesson_date=data.start_time.date(),
            start_time=data.start_time,
            end_time=data.start_time + timedelta(minutes=50),
        )
    )
    return LessonOut.model_validate(lesson)


@router.get(
    '',
    response_model=list[LessonOut],
    dependencies=[Depends(require_instructor_or_admin)],
    summary='Listar aulas',
    description='Admin visualiza todas as aulas; instrutor visualiza apenas as próprias.',
)
def list_lessons(
    user: User = Depends(get_current_user),
    lesson_service: LessonService = Depends(get_lesson_service),
) -> list[LessonOut]:
    """Retorna aulas por perfil de acesso."""
    instructor_id = user.instructor_id if user.role == UserRole.INSTRUCTOR else None
    lessons = lesson_service.list_lessons(instructor_id=instructor_id)
    return [LessonOut.model_validate(lesson) for lesson in lessons]


@router.post(
    '/{lesson_id}/start',
    response_model=LessonOut,
    dependencies=[Depends(require_instructor_or_admin)],
    summary='Iniciar aula',
    description='Registra validação facial inicial e início do status da aula.',
)
def start_lesson(
    lesson_id: UUID,
    data: FacialCheckIn,
    user: User = Depends(get_current_user),
    lesson_service: LessonService = Depends(get_lesson_service),
) -> LessonOut:
    """Inicia aula com validação facial inicial."""
    lesson = lesson_service.get_lesson(lesson_id)
    if user.role == UserRole.INSTRUCTOR and lesson.instructor_id != user.instructor_id:
        raise AppError('Sem permissão para iniciar essa aula', status_code=403)

    updated = lesson_service.start_lesson(lesson_id=lesson_id, facial_ok=data.success, gps_ok=True)
    return LessonOut.model_validate(updated)


@router.post(
    '/{lesson_id}/gps',
    response_model=LessonOut,
    dependencies=[Depends(require_instructor_or_admin)],
    summary='Registrar ponto GPS',
    description='Registra ponto de localização durante a aula para auditoria de trajeto.',
)
def add_gps_point(
    lesson_id: UUID,
    _: GpsPointIn,
    user: User = Depends(get_current_user),
    lesson_service: LessonService = Depends(get_lesson_service),
) -> LessonOut:
    """Registra ponto intermediário de GPS na aula."""
    lesson = lesson_service.get_lesson(lesson_id)
    if user.role == UserRole.INSTRUCTOR and lesson.instructor_id != user.instructor_id:
        raise AppError('Sem permissão para enviar GPS dessa aula', status_code=403)

    updated = lesson_service.add_gps_point(lesson_id=lesson_id)
    return LessonOut.model_validate(updated)


@router.post(
    '/{lesson_id}/finish',
    response_model=LessonOut,
    dependencies=[Depends(require_instructor_or_admin)],
    summary='Encerrar aula',
    description='Registra facial final, valida GPS e define status final (finalizada/pendente).',
)
def finish_lesson(
    lesson_id: UUID,
    data: FacialCheckIn,
    user: User = Depends(get_current_user),
    lesson_service: LessonService = Depends(get_lesson_service),
) -> LessonOut:
    """Encerra aula e aplica regras de validação e débito."""
    lesson = lesson_service.get_lesson(lesson_id)
    if user.role == UserRole.INSTRUCTOR and lesson.instructor_id != user.instructor_id:
        raise AppError('Sem permissão para encerrar essa aula', status_code=403)

    updated = lesson_service.finish_lesson(lesson_id=lesson_id, facial_ok=data.success, gps_ok=True)
    return LessonOut.model_validate(updated)


@router.delete(
    '/{lesson_id}',
    dependencies=[Depends(require_admin)],
    summary='Remover aula',
    description='Remove aula pelo ID (somente admin).',
    status_code=204,
)
def delete_lesson(lesson_id: UUID, lesson_service: LessonService = Depends(get_lesson_service)) -> None:
    """Exclusão de aula (somente admin)."""
    lesson_service.delete_lesson(lesson_id)


@router.patch(
    '/{lesson_id}',
    response_model=LessonOut,
    dependencies=[Depends(require_admin)],
    summary='Reagendar aula',
    description='Atualiza o horário da aula (somente admin).',
)
def reschedule_lesson(
    lesson_id: UUID,
    data: LessonReschedule,
    lesson_service: LessonService = Depends(get_lesson_service),
) -> LessonOut:
    """Reagenda aula respeitando regras de horário e limite diário."""
    updated = lesson_service.reschedule_lesson(lesson_id=lesson_id, start_time=data.start_time)
    return LessonOut.model_validate(updated)
