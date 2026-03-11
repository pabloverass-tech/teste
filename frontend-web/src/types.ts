export type UserRole = 'admin' | 'instructor';

export interface LoginResponse {
  access_token: string;
  token_type: 'bearer';
}

export interface UserMe {
  username: string;
  role: UserRole;
  instructor_id: string | null;
  active: boolean;
}

export interface UserListItem {
  username: string;
  role: UserRole;
  instructor_id: string | null;
  active: boolean;
}

export interface UserCreatePayload {
  username: string;
  password: string;
  role: UserRole;
  instructor_id: string | null;
  active: boolean;
}

export interface UserUpdatePayload {
  role?: UserRole;
  instructor_id?: string | null;
  active?: boolean | null;
}

export interface DashboardData {
  total_lessons_today: number;
  finished_today: number;
  pending_today: number;
  active_instructors: number;
}

export interface StudentReport {
  student_id: string;
  full_name: string;
  contracted_lessons: number;
  lesson_balance: number;
  total_validated_lessons: number;
}

export interface InstructorReport {
  instructor_id: string;
  full_name: string;
  total_lessons: number;
  validated_lessons: number;
  pending_lessons: number;
}

export interface Student {
  id: string;
  full_name: string;
  cpf: string;
  phone: string;
  category: 'A' | 'B' | 'AB' | 'D';
  renach: string;
  contracted_lessons: number;
  lesson_balance: number;
}

export interface Instructor {
  id: string;
  full_name: string;
  cpf: string;
  vehicle_type: 'carro' | 'moto' | 'onibus';
  daily_limit: number;
  active: boolean;
}

export interface Vehicle {
  id: string;
  plate: string;
  vehicle_type: 'carro' | 'moto' | 'onibus';
  category: 'A' | 'B' | 'AB' | 'D';
  active: boolean;
}

export interface Lesson {
  id: string;
  instructor_id: string;
  student_id: string;
  vehicle_id: string;
  lesson_date: string;
  start_time: string;
  end_time: string;
  status: 'agendada' | 'em_andamento' | 'finalizada' | 'pendente';
}
