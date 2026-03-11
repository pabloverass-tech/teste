"""Endpoints de relatório para coordenação/admin."""

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import get_report_service, require_admin
from app.api.v1.schemas import DashboardOut, InstructorReportOut, StudentReportOut
from app.application.services import ReportService

router = APIRouter(prefix='/reports', tags=['Relatórios'])


@router.get(
    '/dashboard',
    response_model=DashboardOut,
    dependencies=[Depends(require_admin)],
    summary='Dashboard operacional',
    description='Consolida total de aulas do dia, finalizadas, pendentes e instrutores ativos.',
)
def dashboard(report_service: ReportService = Depends(get_report_service)) -> DashboardOut:
    """Resumo diário para visão rápida da operação."""
    data = report_service.dashboard(for_date=date.today())
    return DashboardOut(**data)


@router.get(
    '/students/{student_id}',
    response_model=StudentReportOut,
    dependencies=[Depends(require_admin)],
    summary='Relatório por aluno',
    description='Mostra contratado, saldo e total de aulas validadas de um aluno.',
)
def student_report(student_id: UUID, report_service: ReportService = Depends(get_report_service)) -> StudentReportOut:
    """Relatório detalhado de um aluno."""
    data = report_service.student_report(student_id)
    return StudentReportOut(**data)


@router.get(
    '/instructors/{instructor_id}',
    response_model=InstructorReportOut,
    dependencies=[Depends(require_admin)],
    summary='Relatório por instrutor',
    description='Retorna total de aulas, validadas e pendentes para o instrutor informado.',
)
def instructor_report(
    instructor_id: UUID,
    report_service: ReportService = Depends(get_report_service),
) -> InstructorReportOut:
    """Relatório detalhado de um instrutor."""
    data = report_service.instructor_report(instructor_id)
    return InstructorReportOut(**data)
