import { FormEvent, useEffect, useState } from 'react';

import { api } from '../lib/api';
import { downloadCsv } from '../lib/csv';
import { Student } from '../types';

const defaultForm = {
  full_name: '',
  cpf: '',
  phone: '',
  category: 'B',
  renach: '',
  contracted_lessons: 20,
};

export default function StudentsPage() {
  const [students, setStudents] = useState<Student[]>([]);
  const [form, setForm] = useState(defaultForm);
  const [editing, setEditing] = useState<Student | null>(null);
  const [editForm, setEditForm] = useState<Student | null>(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const pageSize = 6;

  async function loadStudents() {
    const response = await api.get<Student[]>('/registry/students');
    setStudents(response.data);
  }

  useEffect(() => {
    void loadStudents().catch(() => setError('Nao foi possivel carregar alunos.'));
  }, []);

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('/registry/students', form);
      setForm(defaultForm);
      setSuccess('Aluno criado com sucesso.');
      await loadStudents();
    } catch {
      setError('Falha ao criar aluno. Verifique se o usuario e admin e CPF/RENACH sao unicos.');
    }
  }

  async function handleUpdate(event: FormEvent) {
    event.preventDefault();
    if (!editing || !editForm) return;
    setError('');
    setSuccess('');
    try {
      await api.patch(`/registry/students/${editing.id}`, {
        full_name: editForm.full_name,
        cpf: editForm.cpf,
        phone: editForm.phone,
        category: editForm.category,
        renach: editForm.renach,
        contracted_lessons: editForm.contracted_lessons,
        lesson_balance: editForm.lesson_balance,
      });
      setSuccess('Aluno atualizado.');
      setEditing(null);
      setEditForm(null);
      await loadStudents();
    } catch {
      setError('Falha ao atualizar aluno.');
    }
  }

  async function handleDelete(studentId: string) {
    setError('');
    setSuccess('');
    try {
      await api.delete(`/registry/students/${studentId}`);
      setSuccess('Aluno removido.');
      await loadStudents();
    } catch {
      setError('Falha ao remover aluno.');
    }
  }

  function exportCsv() {
    const rows = filtered.map((student) => ({
      id: student.id,
      full_name: student.full_name,
      cpf: student.cpf,
      phone: student.phone,
      category: student.category,
      renach: student.renach,
      contracted_lessons: student.contracted_lessons,
      lesson_balance: student.lesson_balance,
    }));
    downloadCsv('alunos.csv', rows);
  }

  function startEdit(student: Student) {
    setEditing(student);
    setEditForm({ ...student });
  }

  const totalBalance = students.reduce((acc, student) => acc + student.lesson_balance, 0);
  const filtered = students.filter((student) => {
    const target = `${student.full_name} ${student.cpf} ${student.renach}`.toLowerCase();
    return target.includes(query.toLowerCase());
  });
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <section className="page">
      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Total de alunos</div>
          <strong>{students.length}</strong>
          <span className="badge">Base ativa</span>
        </article>
        <article className="card stat-card accent">
          <div className="stat-title">Saldo total</div>
          <strong>{totalBalance}</strong>
          <span className="badge success">Aulas disponiveis</span>
        </article>
        <article className="card stat-card warn">
          <div className="stat-title">Categorias atendidas</div>
          <strong>4</strong>
          <span className="badge warning">A, B, AB, D</span>
        </article>
      </div>

      <div className="grid-2">
        <div className="stack">
          <form className="card" onSubmit={handleCreate}>
            <h3>Novo aluno</h3>
            <p className="muted">Cadastre rapidamente um aluno e inicialize o saldo.</p>
            <label>
              Nome
              <input
                value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                required
              />
            </label>
            <label>
              CPF
              <input value={form.cpf} onChange={(e) => setForm({ ...form, cpf: e.target.value })} required />
            </label>
            <label>
              Telefone
              <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} required />
            </label>
            <label>
              RENACH
              <input value={form.renach} onChange={(e) => setForm({ ...form, renach: e.target.value })} required />
            </label>
            <label>
              Categoria
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value as 'A' | 'B' | 'AB' | 'D' })}
              >
                <option value="A">A</option>
                <option value="B">B</option>
                <option value="AB">AB</option>
                <option value="D">D</option>
              </select>
            </label>
            <label>
              Aulas contratadas
              <input
                type="number"
                min={1}
                value={form.contracted_lessons}
                onChange={(e) => setForm({ ...form, contracted_lessons: Number(e.target.value) })}
                required
              />
            </label>
            {error ? <span className="error">{error}</span> : null}
            {success ? <span className="success">{success}</span> : null}
            <button className="btn" type="submit">
              Salvar aluno
            </button>
          </form>

          <form className="card" onSubmit={handleUpdate}>
            <h3>Editar aluno</h3>
            {editing && editForm ? (
              <>
                <label>
                  Nome
                  <input
                    value={editForm.full_name}
                    onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })}
                    required
                  />
                </label>
                <label>
                  CPF
                  <input
                    value={editForm.cpf}
                    onChange={(e) => setEditForm({ ...editForm, cpf: e.target.value })}
                    required
                  />
                </label>
                <label>
                  Telefone
                  <input
                    value={editForm.phone}
                    onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
                    required
                  />
                </label>
                <label>
                  RENACH
                  <input
                    value={editForm.renach}
                    onChange={(e) => setEditForm({ ...editForm, renach: e.target.value })}
                    required
                  />
                </label>
                <label>
                  Categoria
                  <select
                    value={editForm.category}
                    onChange={(e) =>
                      setEditForm({ ...editForm, category: e.target.value as 'A' | 'B' | 'AB' | 'D' })
                    }
                  >
                    <option value="A">A</option>
                    <option value="B">B</option>
                    <option value="AB">AB</option>
                    <option value="D">D</option>
                  </select>
                </label>
                <label>
                  Aulas contratadas
                  <input
                    type="number"
                    min={1}
                    value={editForm.contracted_lessons}
                    onChange={(e) =>
                      setEditForm({ ...editForm, contracted_lessons: Number(e.target.value) })
                    }
                    required
                  />
                </label>
                <label>
                  Saldo atual
                  <input
                    type="number"
                    min={0}
                    value={editForm.lesson_balance}
                    onChange={(e) => setEditForm({ ...editForm, lesson_balance: Number(e.target.value) })}
                    required
                  />
                </label>
                <div className="row">
                  <button className="btn" type="submit">
                    Salvar
                  </button>
                  <button
                    className="btn ghost"
                    type="button"
                    onClick={() => {
                      setEditing(null);
                      setEditForm(null);
                    }}
                  >
                    Cancelar
                  </button>
                </div>
              </>
            ) : (
              <p className="muted">Selecione um aluno na tabela para editar.</p>
            )}
          </form>
        </div>

        <div className="card">
          <div className="table-header">
            <div>
              <h3>Lista de alunos</h3>
              <p className="muted">Base geral com saldo e categoria.</p>
            </div>
            <div className="chip-row">
              <input
                className="input-chip"
                placeholder="Buscar por nome, CPF ou RENACH"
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
                  <th>Nome</th>
                  <th>CPF</th>
                  <th>Categoria</th>
                  <th>Saldo</th>
                  <th>Acoes</th>
                </tr>
              </thead>
              <tbody>
                {paged.map((student) => (
                  <tr key={student.id}>
                    <td>{student.full_name}</td>
                    <td>{student.cpf}</td>
                    <td>{student.category}</td>
                    <td>{student.lesson_balance}</td>
                    <td className="table-actions">
                      <button className="btn ghost" type="button" onClick={() => startEdit(student)}>
                        Editar
                      </button>
                      <button
                        className="btn btn-danger"
                        type="button"
                        onClick={() => handleDelete(student.id)}
                      >
                        Remover
                      </button>
                    </td>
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
      </div>
    </section>
  );
}
