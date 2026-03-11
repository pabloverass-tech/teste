"""Endpoints da lista de espera."""

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import get_waitlist_service, require_admin
from app.api.v1.schemas import LessonOut, WaitlistCreate, WaitlistOut
from app.application.services import WaitlistService
from app.domain.entities import WaitlistEntry

router = APIRouter(prefix='/waitlist', tags=['Lista de Espera'])


@router.post(
    '',
    response_model=WaitlistOut,
    dependencies=[Depends(require_admin)],
    summary='Adicionar à lista de espera',
    description='Inclui aluno na fila para ocupar vaga eventual por ausência/falta.',
)
def add_waitlist(data: WaitlistCreate, waitlist_service: WaitlistService = Depends(get_waitlist_service)) -> WaitlistOut:
    """Cria entrada de lista de espera."""
    entry = waitlist_service.add_entry(
        WaitlistEntry(student_id=data.student_id, desired_lessons=data.desired_lessons)
    )
    return WaitlistOut.model_validate(entry)


@router.get(
    '',
    response_model=list[WaitlistOut],
    dependencies=[Depends(require_admin)],
    summary='Listar lista de espera',
    description='Retorna fila ordenada por data de cadastro (mais antigo primeiro).',
)
def list_waitlist(waitlist_service: WaitlistService = Depends(get_waitlist_service)) -> list[WaitlistOut]:
    """Lista fila atual de espera."""
    return [WaitlistOut.model_validate(entry) for entry in waitlist_service.list_entries()]


@router.post(
    '/allocate/{original_lesson_id}/{entry_id}',
    response_model=LessonOut,
    dependencies=[Depends(require_admin)],
    summary='Alocar vaga para lista de espera',
    description='Cria aula substituta para vaga de falta sem alterar saldo do aluno faltante original.',
)
def allocate_waitlist(
    original_lesson_id: UUID,
    entry_id: UUID,
    waitlist_service: WaitlistService = Depends(get_waitlist_service),
) -> LessonOut:
    """Transforma vaga aberta em nova aula para aluno da fila."""
    lesson = waitlist_service.allocate_for_absence(original_lesson_id, entry_id)
    return LessonOut.model_validate(lesson)
