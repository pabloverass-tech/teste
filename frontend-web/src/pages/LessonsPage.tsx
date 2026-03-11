import { FormEvent, useEffect, useState } from 'react';

import { api } from '../lib/api';
import { downloadCsv } from '../lib/csv';
import { useAuth } from '../lib/auth-context';
import { Lesson } from '../types';

export default function LessonsPage() {
  const { user } = useAuth();
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const [editing, setEditing] = useState<Lesson | null>(null);
  const [newStart, setNewStart] = useState('');
  const pageSize = 6;

  useEffect(() => {
    async function loadLessons() {
      try {
        const response = await api.get<Lesson[]>('/lessons');
        setLessons(response.data);
      } catch {
        setError('Nao foi possivel carregar as aulas.');
      }
    }

    void loadLessons();
  }, []);

  async function handleDelete(lessonId: string) {
    setError('');
    setSuccess('');
    try {
      await api.delete(`/lessons/${lessonId}`);
      setLessons((current) => current.filter((lesson) => lesson.id !== lessonId));
      setSuccess('Aula removida.');
    } catch {
      setError('Falha ao remover aula.');
    }
  }

  function startEdit(lesson: Lesson) {
    setEditing(lesson);
    const iso = new Date(lesson.start_time).toISOString();
    setNewStart(iso.slice(0, 16));
  }

  async function handleReschedule(event: FormEvent) {
    event.preventDefault();
    if (!editing || !newStart) return;
    setError('');
    setSuccess('');
    try {
      const payload = { start_time: new Date(newStart).toISOString() };
      const response = await api.patch<Lesson>(`/lessons/${editing.id}`, payload);
      setLessons((current) => current.map((lesson) => (lesson.id === editing.id ? response.data : lesson)));
      setSuccess('Aula reagendada.');
      setEditing(null);
      setNewStart('');
    } catch {
      setError('Falha ao reagendar aula.');
    }
  }

  function exportCsv() {
    const rows = filtered.map((lesson) => ({
      id: lesson.id,
      lesson_date: lesson.lesson_date,
      start_time: lesson.start_time,
      end_time: lesson.end_time,
      status: lesson.status,
      student_id: lesson.student_id,
      instructor_id: lesson.instructor_id,
      vehicle_id: lesson.vehicle_id,
    }));
    downloadCsv('aulas.csv', rows);
  }

  const finished = lessons.filter((lesson) => lesson.status === 'finalizada').length;
  const pending = lessons.filter((lesson) => lesson.status === 'pendente').length;
  const filtered = lessons.filter((lesson) => {
    const target = `${lesson.student_id} ${lesson.instructor_id} ${lesson.status}`.toLowerCase();
    return target.includes(query.toLowerCase());
  });
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <section className="page">
      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Aulas na agenda</div>
          <strong>{lessons.length}</strong>
          <span className="badge">Ultimos 7 dias</span>
        </article>
        <article className="card stat-card accent">
          <div className="stat-title">Finalizadas</div>
          <strong>{finished}</strong>
          <span className="badge success">Aulas validadas</span>
        </article>
        <article className="card stat-card warn">
          <div className="stat-title">Pendentes</div>
          <strong>{pending}</strong>
          <span className="badge warning">Ajuste necessario</span>
        </article>
      </div>

      {error ? <div className="card error">{error}</div> : null}
      {success ? <div className="card success">{success}</div> : null}

      <div className="grid-2">
        <div className="card">
          <div className="table-header">
            <div>
              <h3>Agenda detalhada</h3>
              <p className="muted">Visualize status e horarios de cada aula.</p>
            </div>
            <div className="chip-row">
              <input
                className="input-chip"
                placeholder="Buscar por IDs ou status"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setPage(1);
                }}
              />
              <button className="btn ghost" type="button" onClick={exportCsv}>
                Exportar CSV
              </button>
            </div>
          </div>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Data</th>
                  <th>Inicio</th>
                  <th>Status</th>
                  <th>Aluno ID</th>
                  <th>Instrutor ID</th>
                  {user?.role === 'admin' ? <th>Acoes</th> : null}
                </tr>
              </thead>
              <tbody>
                {paged.map((lesson) => (
                  <tr key={lesson.id}>
                    <td>{new Date(lesson.start_time).toLocaleDateString('pt-BR')}</td>
                    <td>{new Date(lesson.start_time).toLocaleTimeString('pt-BR')}</td>
                    <td>{lesson.status}</td>
                    <td>{lesson.student_id}</td>
                    <td>{lesson.instructor_id}</td>
                    {user?.role === 'admin' ? (
                      <td className="table-actions">
                        <button className="btn ghost" type="button" onClick={() => startEdit(lesson)}>
                          Reagendar
                        </button>
                        <button
                          className="btn btn-danger"
                          type="button"
                          onClick={() => handleDelete(lesson.id)}
                        >
                          Remover
                        </button>
                      </td>
                    ) : null}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="pager">
            <button className="btn ghost" type="button" onClick={() => setPage(1)} disabled={page === 1}>
              Inicio
            </button>
            <button
              className="btn ghost"
              type="button"
              onClick={() => setPage((prev) => Math.max(1, prev - 1))}
              disabled={page === 1}
            >
              Anterior
            </button>
            <span className="muted">
              Pagina {page} de {totalPages}
            </span>
            <button
              className="btn ghost"
              type="button"
              onClick={() => setPage((prev) => Math.min(totalPages, prev + 1))}
              disabled={page === totalPages}
            >
              Proxima
            </button>
          </div>
        </div>

        <div className="card">
          <h3>Reagendar aula</h3>
          {editing ? (
            <form onSubmit={handleReschedule} className="stack">
              <p className="muted">Ajuste horario da aula selecionada.</p>
              <label>
                Aula
                <input value={editing.id} disabled />
              </label>
              <label>
                Novo horario
                <input type="datetime-local" value={newStart} onChange={(e) => setNewStart(e.target.value)} required />
              </label>
              <div className="row">
                <button className="btn" type="submit">
                  Salvar
                </button>
                <button className="btn ghost" type="button" onClick={() => setEditing(null)}>
                  Cancelar
                </button>
              </div>
            </form>
          ) : (
            <p className="muted">Selecione uma aula na tabela para reagendar.</p>
          )}
        </div>
      </div>
    </section>
  );
}
