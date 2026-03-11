"""Endpoints de cadastros administrativos."""

from uuid import UUID

from fastapi import APIRouter, Depends

from app.api.deps import get_registry_service, require_admin
from app.api.v1.schemas import (
    InstructorCreate,
    InstructorOut,
    InstructorUpdate,
    StudentCreate,
    StudentOut,
    StudentUpdate,
    VehicleCreate,
    VehicleOut,
    VehicleUpdate,
)
from app.application.services import RegistryService
from app.domain.entities import Instructor, Student, Vehicle

router = APIRouter(prefix='/registry', tags=['Cadastros'])


@router.post(
    '/students',
    response_model=StudentOut,
    dependencies=[Depends(require_admin)],
    summary='Cadastrar aluno',
    description='Cria aluno com saldo inicial igual ao total de aulas contratadas.',
)
def create_student(data: StudentCreate, registry_service: RegistryService = Depends(get_registry_service)) -> StudentOut:
    """Cadastro de aluno (somente admin)."""
    student = registry_service.create_student(
        Student(
            full_name=data.full_name,
            cpf=data.cpf,
            phone=data.phone,
            category=data.category,
            renach=data.renach,
            contracted_lessons=data.contracted_lessons,
            lesson_balance=data.contracted_lessons,
        )
    )
    return StudentOut.model_validate(student)


@router.get(
    '/students',
    response_model=list[StudentOut],
    dependencies=[Depends(require_admin)],
    summary='Listar alunos',
    description='Lista todos os alunos cadastrados com saldo e dados cadastrais.',
)
def list_students(registry_service: RegistryService = Depends(get_registry_service)) -> list[StudentOut]:
    """Listagem de alunos (somente admin)."""
    return [StudentOut.model_validate(student) for student in registry_service.list_students()]


@router.patch(
    '/students/{student_id}',
    response_model=StudentOut,
    dependencies=[Depends(require_admin)],
    summary='Atualizar aluno',
    description='Atualiza dados de um aluno.',
)
def update_student(
    student_id: UUID,
    data: StudentUpdate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> StudentOut:
    """Atualização de aluno (somente admin)."""
    student = registry_service.update_student(
        Student(
            id=student_id,
            full_name=data.full_name,
            cpf=data.cpf,
            phone=data.phone,
            category=data.category,
            renach=data.renach,
            contracted_lessons=data.contracted_lessons,
            lesson_balance=data.lesson_balance,
        )
    )
    return StudentOut.model_validate(student)


@router.delete(
    '/students/{student_id}',
    dependencies=[Depends(require_admin)],
    summary='Remover aluno',
    description='Remove aluno pelo ID.',
    status_code=204,
)
def delete_student(student_id: UUID, registry_service: RegistryService = Depends(get_registry_service)) -> None:
    """Exclusão de aluno (somente admin)."""
    registry_service.delete_student(student_id)


@router.post(
    '/instructors',
    response_model=InstructorOut,
    dependencies=[Depends(require_admin)],
    summary='Cadastrar instrutor',
    description='Cria instrutor e aplica validação de limite diário máximo de 10 aulas.',
)
def create_instructor(
    data: InstructorCreate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> InstructorOut:
    """Cadastro de instrutor (somente admin)."""
    instructor = registry_service.create_instructor(
        Instructor(
            full_name=data.full_name,
            cpf=data.cpf,
            vehicle_type=data.vehicle_type,
            daily_limit=data.daily_limit,
        )
    )
    return InstructorOut.model_validate(instructor)


@router.get(
    '/instructors',
    response_model=list[InstructorOut],
    dependencies=[Depends(require_admin)],
    summary='Listar instrutores',
    description='Lista instrutores ativos/inativos com categoria e limite diário.',
)
def list_instructors(registry_service: RegistryService = Depends(get_registry_service)) -> list[InstructorOut]:
    """Listagem de instrutores (somente admin)."""
    return [InstructorOut.model_validate(instructor) for instructor in registry_service.list_instructors()]


@router.patch(
    '/instructors/{instructor_id}',
    response_model=InstructorOut,
    dependencies=[Depends(require_admin)],
    summary='Atualizar instrutor',
    description='Atualiza dados do instrutor.',
)
def update_instructor(
    instructor_id: UUID,
    data: InstructorUpdate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> InstructorOut:
    """Atualização de instrutor (somente admin)."""
    instructor = registry_service.update_instructor(
        Instructor(
            id=instructor_id,
            full_name=data.full_name,
            cpf=data.cpf,
            vehicle_type=data.vehicle_type,
            daily_limit=data.daily_limit,
            active=data.active,
        )
    )
    return InstructorOut.model_validate(instructor)


@router.delete(
    '/instructors/{instructor_id}',
    dependencies=[Depends(require_admin)],
    summary='Remover instrutor',
    description='Remove instrutor pelo ID.',
    status_code=204,
)
def delete_instructor(
    instructor_id: UUID, registry_service: RegistryService = Depends(get_registry_service)
) -> None:
    """Exclusão de instrutor (somente admin)."""
    registry_service.delete_instructor(instructor_id)


@router.post(
    '/vehicles',
    response_model=VehicleOut,
    dependencies=[Depends(require_admin)],
    summary='Cadastrar veículo',
    description='Registra veículo (carro/moto/ônibus), placa e categoria operacional.',
)
def create_vehicle(data: VehicleCreate, registry_service: RegistryService = Depends(get_registry_service)) -> VehicleOut:
    """Cadastro de veículo (somente admin)."""
    vehicle = registry_service.create_vehicle(
        Vehicle(
            plate=data.plate,
            vehicle_type=data.vehicle_type,
            category=data.category,
        )
    )
    return VehicleOut.model_validate(vehicle)


@router.get(
    '/vehicles',
    response_model=list[VehicleOut],
    dependencies=[Depends(require_admin)],
    summary='Listar veículos',
    description='Lista todos os veículos cadastrados e status de disponibilidade.',
)
def list_vehicles(registry_service: RegistryService = Depends(get_registry_service)) -> list[VehicleOut]:
    """Listagem de veículos (somente admin)."""
    return [VehicleOut.model_validate(vehicle) for vehicle in registry_service.list_vehicles()]


@router.patch(
    '/vehicles/{vehicle_id}',
    response_model=VehicleOut,
    dependencies=[Depends(require_admin)],
    summary='Atualizar veículo',
    description='Atualiza dados do veículo.',
)
def update_vehicle(
    vehicle_id: UUID,
    data: VehicleUpdate,
    registry_service: RegistryService = Depends(get_registry_service),
) -> VehicleOut:
    """Atualização de veículo (somente admin)."""
    vehicle = registry_service.update_vehicle(
        Vehicle(
            id=vehicle_id,
            plate=data.plate,
            vehicle_type=data.vehicle_type,
            category=data.category,
            active=data.active,
        )
    )
    return VehicleOut.model_validate(vehicle)


@router.delete(
    '/vehicles/{vehicle_id}',
    dependencies=[Depends(require_admin)],
    summary='Remover veículo',
    description='Remove veículo pelo ID.',
    status_code=204,
)
def delete_vehicle(vehicle_id: UUID, registry_service: RegistryService = Depends(get_registry_service)) -> None:
    """Exclusão de veículo (somente admin)."""
    registry_service.delete_vehicle(vehicle_id)
