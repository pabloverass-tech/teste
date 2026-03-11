import { useEffect, useState } from 'react';

import { api } from '../lib/api';
import { downloadCsv } from '../lib/csv';
import { Instructor, InstructorReport, Student, StudentReport } from '../types';

export default function ReportsPage() {
  const [students, setStudents] = useState<Student[]>([]);
  const [instructors, setInstructors] = useState<Instructor[]>([]);
  const [studentId, setStudentId] = useState('');
  const [instructorId, setInstructorId] = useState('');
  const [studentReport, setStudentReport] = useState<StudentReport | null>(null);
  const [instructorReport, setInstructorReport] = useState<InstructorReport | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([
      api.get<Student[]>('/registry/students'),
      api.get<Instructor[]>('/registry/instructors'),
    ])
      .then(([studentsResponse, instructorsResponse]) => {
        setStudents(studentsResponse.data);
        setInstructors(instructorsResponse.data);
      })
      .catch(() => setError('Nao foi possivel carregar dados para relatorios.'));
  }, []);

  async function loadStudentReport() {
    setError('');
    if (!studentId) return;
    try {
      const response = await api.get<StudentReport>(`/reports/students/${studentId}`);
      setStudentReport(response.data);
    } catch {
      setError('Falha ao gerar relatorio de aluno.');
    }
  }

  async function loadInstructorReport() {
    setError('');
    if (!instructorId) return;
    try {
      const response = await api.get<InstructorReport>(`/reports/instructors/${instructorId}`);
      setInstructorReport(response.data);
    } catch {
      setError('Falha ao gerar relatorio de instrutor.');
    }
  }

  function exportStudentReport() {
    if (!studentReport) return;
    downloadCsv('relatorio-aluno.csv', [
      {
        student_id: studentReport.student_id,
        full_name: studentReport.full_name,
        contracted_lessons: studentReport.contracted_lessons,
        lesson_balance: studentReport.lesson_balance,
        total_validated_lessons: studentReport.total_validated_lessons,
      },
    ]);
  }

  function exportInstructorReport() {
    if (!instructorReport) return;
    downloadCsv('relatorio-instrutor.csv', [
      {
        instructor_id: instructorReport.instructor_id,
        full_name: instructorReport.full_name,
        total_lessons: instructorReport.total_lessons,
        validated_lessons: instructorReport.validated_lessons,
        pending_lessons: instructorReport.pending_lessons,
      },
    ]);
  }

  return (
    <section className="page">
      <div className="card hero">
        <div>
          <p className="eyebrow">Relatorios</p>
          <h3>Indicadores por aluno e instrutor</h3>
          <p className="muted">Gere relatorios pontuais para acompanhamento de desempenho.</p>
        </div>
        <div className="hero-actions">
          <button className="btn ghost" type="button" onClick={loadStudentReport}>
            Gerar aluno
          </button>
          <button className="btn" type="button" onClick={loadInstructorReport}>
            Gerar instrutor
          </button>
        </div>
      </div>

      {error ? <div className="card error">{error}</div> : null}

      <div className="grid-2">
        <div className="card">
          <h3>Relatorio do aluno</h3>
          <label>
            Selecionar aluno
            <select value={studentId} onChange={(e) => setStudentId(e.target.value)}>
              <option value="">Selecione</option>
              {students.map((student) => (
                <option key={student.id} value={student.id}>
                  {student.full_name}
                </option>
              ))}
            </select>
          </label>
          <button className="btn ghost" type="button" onClick={exportStudentReport} disabled={!studentReport}>
            Exportar CSV
          </button>
          {studentReport ? (
            <div className="report-grid">
              <div className="report-card">
                <span>Contratadas</span>
                <strong>{studentReport.contracted_lessons}</strong>
              </div>
              <div className="report-card">
                <span>Saldo</span>
                <strong>{studentReport.lesson_balance}</strong>
              </div>
              <div className="report-card">
                <span>Validadas</span>
                <strong>{studentReport.total_validated_lessons}</strong>
              </div>
            </div>
          ) : (
            <p className="muted">Selecione um aluno e gere o relatorio.</p>
          )}
        </div>

        <div className="card">
          <h3>Relatorio do instrutor</h3>
          <label>
            Selecionar instrutor
            <select value={instructorId} onChange={(e) => setInstructorId(e.target.value)}>
              <option value="">Selecione</option>
              {instructors.map((instructor) => (
                <option key={instructor.id} value={instructor.id}>
                  {instructor.full_name}
                </option>
              ))}
            </select>
          </label>
          <button
            className="btn ghost"
            type="button"
            onClick={exportInstructorReport}
            disabled={!instructorReport}
          >
            Exportar CSV
          </button>
          {instructorReport ? (
            <div className="report-grid">
              <div className="report-card">
                <span>Total de aulas</span>
                <strong>{instructorReport.total_lessons}</strong>
              </div>
              <div className="report-card">
                <span>Validadas</span>
                <strong>{instructorReport.validated_lessons}</strong>
              </div>
              <div className="report-card">
                <span>Pendentes</span>
                <strong>{instructorReport.pending_lessons}</strong>
              </div>
            </div>
          ) : (
            <p className="muted">Selecione um instrutor e gere o relatorio.</p>
          )}
        </div>
      </div>
    </section>
  );
}
