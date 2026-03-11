"""Serviços de aplicação (regras de negócio).

Esta camada orquestra entidades + repositórios, aplicando as regras
funcionais da autoescola antes de salvar/retornar dados.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from app.application.exceptions import AppError
from sqlalchemy.exc import SQLAlchemyError
from app.application.repositories import (
    InstructorRepository,
    LessonRepository,
    SettingsRepository,
    StudentRepository,
    UserRepository,
    VehicleRepository,
    WaitlistRepository,
)
from app.core.security import hash_password, verify_password
from app.domain.entities import Instructor, Lesson, Student, User, Vehicle, WaitlistEntry
from app.domain.enums import LessonStatus, UserRole


class AuthService:
    """Regras de autenticação."""

    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def authenticate(self, username: str, password: str) -> User:
        """Valida credenciais e retorna usuário autenticado."""
        user = self.users.get_by_username(username)
        if not user or not verify_password(password, user.password_hash):
            raise AppError('Usuário ou senha inválidos', status_code=401)
        if not user.active:
            raise AppError('Usuário inativo', status_code=403)
        return user

    def authenticate_external(self, username: str) -> User:
        """Valida usuário externo (OAuth) apenas por identidade."""
        user = self.users.get_by_username(username)
        if not user:
            raise AppError('Usuário não autorizado', status_code=403)
        if not user.active:
            raise AppError('Usuário inativo', status_code=403)
        return user


class UserService:
    """Gestão administrativa de usuários."""

    def __init__(self, users: UserRepository, instructors: InstructorRepository) -> None:
        self.users = users
        self.instructors = instructors

    def list_users(
        self,
        role: UserRole | None = None,
        active: bool | None = None,
        instructor_id: UUID | None = None,
    ) -> list[User]:
        users = self.users.list_all()
        if role is not None:
            users = [user for user in users if user.role == role]
        if active is not None:
            users = [user for user in users if user.active == active]
        if instructor_id is not None:
            users = [user for user in users if user.instructor_id == instructor_id]
        return users

    def create_user(
        self,
        username: str,
        password: str,
        role: UserRole,
        instructor_id: UUID | None,
        active: bool = True,
    ) -> User:
        if self.users.get_by_username(username):
            raise AppError('Usuário já existe', status_code=409)

        if role == UserRole.INSTRUCTOR and not instructor_id:
            raise AppError('Instrutor precisa de vínculo com instructor_id', status_code=422)

        if role == UserRole.ADMIN and instructor_id:
            raise AppError('Usuário admin não pode ter instructor_id', status_code=422)

        if instructor_id and not self.instructors.get(instructor_id):
            raise AppError('Instrutor não encontrado', status_code=404)

        user = User(
            username=username,
            password_hash=hash_password(password),
            role=role,
            instructor_id=instructor_id,
            active=active,
        )
        return self.users.create(user)

    def update_password(self, username: str, password: str) -> None:
        user = self.users.get_by_username(username)
        if not user:
            raise AppError('Usuário não encontrado', status_code=404)
        user.password_hash = hash_password(password)
        self.users.update(user)

    def change_own_password(self, username: str, current_password: str, new_password: str) -> None:
        user = self.users.get_by_username(username)
        if not user or not verify_password(current_password, user.password_hash):
            raise AppError('Senha atual inválida', status_code=401)
        user.password_hash = hash_password(new_password)
        self.users.update(user)

    def update_user(
        self,
        username: str,
        role: UserRole | None,
        instructor_id: UUID | None,
        active: bool | None,
    ) -> User:
        user = self.users.get_by_username(username)
        if not user:
            raise AppError('Usuário não encontrado', status_code=404)

        new_role = role or user.role
        new_instructor_id = instructor_id if role or instructor_id is not None else user.instructor_id
        new_active = user.active if active is None else active

        if username == 'admin' and new_role != UserRole.ADMIN:
            raise AppError('Usuário admin padrão deve permanecer como admin', status_code=422)
        if username == 'admin' and not new_active:
            raise AppError('Usuário admin padrão não pode ser inativado', status_code=422)
        if new_role == UserRole.INSTRUCTOR and not new_instructor_id:
            raise AppError('Instrutor precisa de vínculo com instructor_id', status_code=422)
        if new_role == UserRole.ADMIN and new_instructor_id:
            raise AppError('Usuário admin não pode ter instructor_id', status_code=422)

        if new_instructor_id and not self.instructors.get(new_instructor_id):
            raise AppError('Instrutor não encontrado', status_code=404)

        user.role = new_role
        user.instructor_id = new_instructor_id
        user.active = new_active
        return self.users.update(user)

    def delete_user(self, username: str) -> None:
        if not self.users.get_by_username(username):
            raise AppError('Usuário não encontrado', status_code=404)
        if username == 'admin':
            raise AppError('Usuário admin padrão não pode ser removido', status_code=422)
        self.users.delete(username)


class RegistryService:
    """Regras dos cadastros (aluno, instrutor, veículo)."""

    def __init__(
        self,
        students: StudentRepository,
        instructors: InstructorRepository,
        vehicles: VehicleRepository,
        settings: SettingsRepository,
    ) -> None:
        self.students = students
        self.instructors = instructors
        self.vehicles = vehicles
        self.settings = settings

    def create_student(self, student: Student) -> Student:
        """Cria aluno com saldo inicial = aulas contratadas."""
        student.lesson_balance = student.contracted_lessons
        return self.students.create(student)

    def update_student(self, student: Student) -> Student:
        """Atualiza dados do aluno."""
        if not self.students.get(student.id):
            raise AppError('Aluno não encontrado', status_code=404)
        return self.students.update(student)

    def create_instructor(self, instructor: Instructor) -> Instructor:
        """Impede limite acima de 10 aulas por dia."""
        max_limit = _get_int_setting(self.settings, 'daily_limit_max', 10)
        if instructor.daily_limit > max_limit:
            raise AppError('Limite diário não pode ser maior que 10', status_code=422)
        return self.instructors.create(instructor)

    def update_instructor(self, instructor: Instructor) -> Instructor:
        """Atualiza dados do instrutor."""
        max_limit = _get_int_setting(self.settings, 'daily_limit_max', 10)
        if instructor.daily_limit > max_limit:
            raise AppError('Limite diário não pode ser maior que 10', status_code=422)
        if not self.instructors.get(instructor.id):
            raise AppError('Instrutor não encontrado', status_code=404)
        return self.instructors.update(instructor)

    def create_vehicle(self, vehicle: Vehicle) -> Vehicle:
        """Cria veículo sem regra adicional no momento."""
        return self.vehicles.create(vehicle)

    def update_vehicle(self, vehicle: Vehicle) -> Vehicle:
        """Atualiza veículo."""
        if not self.vehicles.get(vehicle.id):
            raise AppError('Veículo não encontrado', status_code=404)
        return self.vehicles.update(vehicle)

    def list_students(self) -> list[Student]:
        return self.students.list_all()

    def list_instructors(self) -> list[Instructor]:
        return self.instructors.list_all()

    def list_vehicles(self) -> list[Vehicle]:
        return self.vehicles.list_all()

    def delete_student(self, student_id: UUID) -> None:
        if not self.students.get(student_id):
            raise AppError('Aluno não encontrado', status_code=404)
        try:
            self.students.delete(student_id)
        except SQLAlchemyError:
            raise AppError('Aluno possui vínculos e não pode ser removido', status_code=409) from None

    def delete_instructor(self, instructor_id: UUID) -> None:
        if not self.instructors.get(instructor_id):
            raise AppError('Instrutor não encontrado', status_code=404)
        try:
            self.instructors.delete(instructor_id)
        except SQLAlchemyError:
            raise AppError('Instrutor possui vínculos e não pode ser removido', status_code=409) from None

    def delete_vehicle(self, vehicle_id: UUID) -> None:
        if not self.vehicles.get(vehicle_id):
            raise AppError('Veículo não encontrado', status_code=404)
        try:
            self.vehicles.delete(vehicle_id)
        except SQLAlchemyError:
            raise AppError('Veículo possui vínculos e não pode ser removido', status_code=409) from None


class LessonService:
    """Regras da agenda e validação de aula prática."""

    def __init__(
        self,
        lessons: LessonRepository,
        students: StudentRepository,
        instructors: InstructorRepository,
        vehicles: VehicleRepository,
        settings: SettingsRepository,
    ) -> None:
        self.lessons = lessons
        self.students = students
        self.instructors = instructors
        self.vehicles = vehicles
        self.settings = settings

    def schedule_lesson(self, lesson: Lesson) -> Lesson:
        """Agenda aula validando instrutor, aluno, veículo, horário e limite diário."""
        instructor = self.instructors.get(lesson.instructor_id)
        if not instructor or not instructor.active:
            raise AppError('Instrutor não encontrado ou inativo', status_code=404)

        student = self.students.get(lesson.student_id)
        if not student:
            raise AppError('Aluno não encontrado', status_code=404)

        vehicle = self.vehicles.get(lesson.vehicle_id)
        if not vehicle or not vehicle.active:
            raise AppError('Veículo não encontrado ou inativo', status_code=404)

        lesson.start_time = self._normalize_datetime(lesson.start_time)
        self._validate_schedule_window(lesson.start_time)

        lesson.lesson_date = lesson.start_time.date()
        day_lessons = self.lessons.list_by_instructor_and_date(lesson.instructor_id, lesson.lesson_date)
        if len(day_lessons) >= instructor.daily_limit:
            raise AppError('Instrutor atingiu limite diário de aulas', status_code=422)

        duration = _get_int_setting(self.settings, 'lesson_duration_minutes', 50)
        lesson.end_time = lesson.start_time + timedelta(minutes=duration)
        self._ensure_no_overlaps(day_lessons, lesson.start_time, lesson.end_time)
        return self.lessons.create(lesson)

    def start_lesson(self, lesson_id: UUID, facial_ok: bool, gps_ok: bool) -> Lesson:
        """Marca início da aula com validações do início."""
        lesson = self._get_lesson(lesson_id)
        if lesson.status != LessonStatus.SCHEDULED:
            raise AppError('Aula já foi iniciada ou encerrada', status_code=409)
        lesson.facial_start_ok = facial_ok
        lesson.gps_start_ok = gps_ok
        lesson.status = LessonStatus.IN_PROGRESS
        return self.lessons.update(lesson)

    def add_gps_point(self, lesson_id: UUID) -> Lesson:
        """Adiciona um ponto de GPS durante a aula."""
        lesson = self._get_lesson(lesson_id)
        if lesson.status != LessonStatus.IN_PROGRESS:
            raise AppError('GPS só pode ser registrado durante a aula', status_code=409)
        lesson.gps_points_count += 1
        return self.lessons.update(lesson)

    def finish_lesson(self, lesson_id: UUID, facial_ok: bool, gps_ok: bool) -> Lesson:
        """Finaliza aula e aplica regra de validação/débito."""
        lesson = self._get_lesson(lesson_id)
        if lesson.status != LessonStatus.IN_PROGRESS:
            raise AppError('Aula precisa estar em andamento para finalizar', status_code=409)
        lesson.facial_end_ok = facial_ok
        lesson.gps_end_ok = gps_ok

        student = self.students.get(lesson.student_id)
        if not student:
            raise AppError('Aluno não encontrado', status_code=404)

        # Só finaliza e debita se facial + GPS estiverem válidos.
        if lesson.is_validated and lesson.has_valid_gps:
            lesson.status = LessonStatus.FINISHED
            # Em substituição por lista de espera, não debita aluno original.
            if not lesson.debited and lesson.replaced_from_lesson_id is None:
                if student.lesson_balance <= 0:
                    raise AppError('Aluno sem saldo de aulas', status_code=422)
                student.lesson_balance -= 1
                self.students.update(student)
                lesson.debited = True
        else:
            lesson.status = LessonStatus.PENDING

        return self.lessons.update(lesson)

    def list_lessons(self, instructor_id: UUID | None = None) -> list[Lesson]:
        """Lista aulas; com `instructor_id`, filtra por instrutor."""
        if not instructor_id:
            return self.lessons.list_all()
        return self.lessons.list_by_instructor(instructor_id)

    def _validate_schedule_window(self, start_at: datetime) -> None:
        """Valida janela de horário permitida para aula.

        Regras:
        - Início a partir de 07:00
        - Intervalo obrigatório entre 12:00 e 14:00
        """
        if start_at.tzinfo is None:
            start_at = start_at.replace(tzinfo=UTC)

        start_time = start_at.time()
        start_hour = _get_int_setting(self.settings, 'schedule_start_hour', 7)
        break_start = _get_int_setting(self.settings, 'break_start_hour', 12)
        break_end = _get_int_setting(self.settings, 'break_end_hour', 14)

        if start_time < time(hour=start_hour, minute=0):
            raise AppError('Aulas devem iniciar a partir do horario configurado', status_code=422)
        if time(hour=break_start, minute=0) <= start_time < time(hour=break_end, minute=0):
            raise AppError('Horário de intervalo obrigatório', status_code=422)

    def _get_lesson(self, lesson_id: UUID) -> Lesson:
        """Busca aula por ID e lança erro amigável se não existir."""
        lesson = self.lessons.get(lesson_id)
        if not lesson:
            raise AppError('Aula não encontrada', status_code=404)
        return lesson

    def get_lesson(self, lesson_id: UUID) -> Lesson:
        """Método público para reaproveitar validação de busca."""
        return self._get_lesson(lesson_id)

    def delete_lesson(self, lesson_id: UUID) -> None:
        self._get_lesson(lesson_id)
        try:
            self.lessons.delete(lesson_id)
        except SQLAlchemyError:
            raise AppError('Aula não pode ser removida', status_code=409) from None

    def reschedule_lesson(self, lesson_id: UUID, start_time: datetime) -> Lesson:
        """Reagenda aula mantendo instrutor/aluno/veículo."""
        lesson = self._get_lesson(lesson_id)
        if lesson.status != LessonStatus.SCHEDULED:
            raise AppError('Aula já foi iniciada ou encerrada', status_code=409)

        start_time = self._normalize_datetime(start_time)
        self._validate_schedule_window(start_time)

        day_lessons = self.lessons.list_by_instructor_and_date(lesson.instructor_id, start_time.date())
        other_lessons = [item for item in day_lessons if item.id != lesson.id]
        instructor = self.instructors.get(lesson.instructor_id)
        if instructor and len(other_lessons) >= instructor.daily_limit:
            raise AppError('Instrutor atingiu limite diário de aulas', status_code=422)

        duration = _get_int_setting(self.settings, 'lesson_duration_minutes', 50)
        lesson.lesson_date = start_time.date()
        lesson.start_time = start_time
        lesson.end_time = start_time + timedelta(minutes=duration)
        self._ensure_no_overlaps(other_lessons, lesson.start_time, lesson.end_time)
        return self.lessons.update(lesson)

    @staticmethod
    def _normalize_datetime(value: datetime) -> datetime:
        """Normaliza datetime para timezone explícito (UTC) quando ausente."""
        return value if value.tzinfo is not None else value.replace(tzinfo=UTC)

    @staticmethod
    def _ensure_no_overlaps(lessons: list[Lesson], start_time: datetime, end_time: datetime) -> None:
        """Evita sobreposição de horários na mesma agenda."""
        for item in lessons:
            if start_time < item.end_time and end_time > item.start_time:
                raise AppError('Instrutor já possui aula nesse horário', status_code=409)


class WaitlistService:
    """Regras da lista de espera."""

    def __init__(
        self,
        waitlist: WaitlistRepository,
        lessons: LessonRepository,
        students: StudentRepository,
    ) -> None:
        self.waitlist = waitlist
        self.lessons = lessons
        self.students = students

    def add_entry(self, entry: WaitlistEntry) -> WaitlistEntry:
        """Adiciona aluno na fila de espera."""
        student = self.students.get(entry.student_id)
        if not student:
            raise AppError('Aluno não encontrado', status_code=404)
        return self.waitlist.create(entry)

    def list_entries(self) -> list[WaitlistEntry]:
        """Lista fila por ordem definida no repositório."""
        return self.waitlist.list_all()

    def allocate_for_absence(self, original_lesson_id: UUID, waitlist_entry_id: UUID) -> Lesson:
        """Cria aula substituta a partir de falta em aula original."""
        original = self.lessons.get(original_lesson_id)
        if not original:
            raise AppError('Aula original não encontrada', status_code=404)

        entries = self.waitlist.list_all()
        entry = next((item for item in entries if item.id == waitlist_entry_id), None)
        if not entry:
            raise AppError('Entrada de lista de espera não encontrada', status_code=404)

        replacement = Lesson(
            instructor_id=original.instructor_id,
            student_id=entry.student_id,
            vehicle_id=original.vehicle_id,
            lesson_date=original.lesson_date,
            start_time=original.start_time,
            end_time=original.end_time,
            replaced_from_lesson_id=original.id,
        )
        self.waitlist.remove(entry.id)
        return self.lessons.create(replacement)


class ReportService:
    """Regras de agregação para relatórios."""

    def __init__(
        self,
        students: StudentRepository,
        instructors: InstructorRepository,
        lessons: LessonRepository,
    ) -> None:
        self.students = students
        self.instructors = instructors
        self.lessons = lessons

    def dashboard(self, for_date: date) -> dict:
        """Resumo diário para dashboard administrativo."""
        lessons = [lesson for lesson in self.lessons.list_all() if lesson.lesson_date == for_date]
        return {
            'total_lessons_today': len(lessons),
            'finished_today': len([lesson for lesson in lessons if lesson.status == LessonStatus.FINISHED]),
            'pending_today': len([lesson for lesson in lessons if lesson.status == LessonStatus.PENDING]),
            'active_instructors': len([inst for inst in self.instructors.list_all() if inst.active]),
        }

    def student_report(self, student_id: UUID) -> dict:
        """Relatório individual de aluno."""
        student = self.students.get(student_id)
        if not student:
            raise AppError('Aluno não encontrado', status_code=404)

        lessons = [lesson for lesson in self.lessons.list_all() if lesson.student_id == student_id]
        validated = len([lesson for lesson in lessons if lesson.status == LessonStatus.FINISHED])

        return {
            'student_id': student.id,
            'full_name': student.full_name,
            'contracted_lessons': student.contracted_lessons,
            'lesson_balance': student.lesson_balance,
            'total_validated_lessons': validated,
        }

    def instructor_report(self, instructor_id: UUID) -> dict:
        """Relatório individual de instrutor."""
        instructor = self.instructors.get(instructor_id)
        if not instructor:
            raise AppError('Instrutor não encontrado', status_code=404)

        lessons = [lesson for lesson in self.lessons.list_all() if lesson.instructor_id == instructor_id]
        validated = len([lesson for lesson in lessons if lesson.status == LessonStatus.FINISHED])
        pending = len([lesson for lesson in lessons if lesson.status == LessonStatus.PENDING])

        return {
            'instructor_id': instructor.id,
            'full_name': instructor.full_name,
            'total_lessons': len(lessons),
            'validated_lessons': validated,
            'pending_lessons': pending,
        }


def ensure_role(user: User, allowed: set[UserRole]) -> None:
    """Helper opcional para validar permissão por papel."""
    if user.role not in allowed:
        raise AppError('Sem permissão para esta ação', status_code=403)


class SettingsService:
    """Gestao de configuracoes do sistema."""

    DEFAULTS = {
        'schedule_start_hour': 7,
        'break_start_hour': 12,
        'break_end_hour': 14,
        'lesson_duration_minutes': 50,
        'daily_limit_max': 10,
    }

    def __init__(self, settings: SettingsRepository) -> None:
        self.settings = settings

    def get_settings(self) -> dict[str, int]:
        stored = self.settings.list_all()
        result = dict(self.DEFAULTS)
        for key, value in stored.items():
            if key in result:
                result[key] = int(value)
        return result

    def update_settings(self, data: dict[str, int]) -> dict[str, int]:
        for key, value in data.items():
            if key not in self.DEFAULTS:
                continue
            self.settings.set(key, str(value))
        return self.get_settings()


def _get_int_setting(settings: SettingsRepository, key: str, default: int) -> int:
    raw = settings.get(key)
    try:
        return int(raw) if raw is not None else default
    except ValueError:
        return default
