import { FormEvent, useEffect, useState } from 'react';

import { api } from '../lib/api';
import { downloadCsv } from '../lib/csv';
import { Instructor } from '../types';

const defaultForm: Omit<Instructor, 'id'> = {
  full_name: '',
  cpf: '',
  vehicle_type: 'carro',
  daily_limit: 10,
  active: true,
};

export default function InstructorsPage() {
  const [instructors, setInstructors] = useState<Instructor[]>([]);
  const [form, setForm] = useState(defaultForm);
  const [editing, setEditing] = useState<Instructor | null>(null);
  const [editForm, setEditForm] = useState<Instructor | null>(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const pageSize = 6;

  async function loadInstructors() {
    const response = await api.get<Instructor[]>('/registry/instructors');
    setInstructors(response.data);
  }

  useEffect(() => {
    void loadInstructors().catch(() => setError('Nao foi possivel carregar instrutores.'));
  }, []);

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('/registry/instructors', form);
      setForm(defaultForm);
      setSuccess('Instrutor criado com sucesso.');
      await loadInstructors();
    } catch {
      setError('Falha ao criar instrutor.');
    }
  }

  async function handleUpdate(event: FormEvent) {
    event.preventDefault();
    if (!editing || !editForm) return;
    setError('');
    setSuccess('');
    try {
      await api.patch(`/registry/instructors/${editing.id}`, {
        full_name: editForm.full_name,
        cpf: editForm.cpf,
        vehicle_type: editForm.vehicle_type,
        daily_limit: editForm.daily_limit,
        active: editForm.active,
      });
      setSuccess('Instrutor atualizado.');
      setEditing(null);
      setEditForm(null);
      await loadInstructors();
    } catch {
      setError('Falha ao atualizar instrutor.');
    }
  }

  async function handleDelete(instructorId: string) {
    setError('');
    setSuccess('');
    try {
      await api.delete(`/registry/instructors/${instructorId}`);
      setSuccess('Instrutor removido.');
      await loadInstructors();
    } catch {
      setError('Falha ao remover instrutor.');
    }
  }

  function exportCsv() {
    const rows = filtered.map((inst) => ({
      id: inst.id,
      full_name: inst.full_name,
      cpf: inst.cpf,
      vehicle_type: inst.vehicle_type,
      daily_limit: inst.daily_limit,
      active: inst.active,
    }));
    downloadCsv('instrutores.csv', rows);
  }

  function startEdit(instructor: Instructor) {
    setEditing(instructor);
    setEditForm({ ...instructor });
  }

  const filtered = instructors.filter((inst) => {
    const target = `${inst.full_name} ${inst.cpf}`.toLowerCase();
    return target.includes(query.toLowerCase());
  });
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <section className="page">
      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Instrutores</div>
          <strong>{instructors.length}</strong>
          <span className="badge">Equipe ativa</span>
        </article>
      </div>

      <div className="grid-2">
        <div className="stack">
          <form className="card" onSubmit={handleCreate}>
            <h3>Novo instrutor</h3>
            <label>
              Nome
              <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
            </label>
            <label>
              CPF
              <input value={form.cpf} onChange={(e) => setForm({ ...form, cpf: e.target.value })} required />
            </label>
            <label>
              Tipo de veiculo
              <select
                value={form.vehicle_type}
                onChange={(e) => setForm({ ...form, vehicle_type: e.target.value as Instructor['vehicle_type'] })}
              >
                <option value="carro">Carro</option>
                <option value="moto">Moto</option>
                <option value="onibus">Onibus</option>
              </select>
            </label>
            <label>
              Limite diario
              <input
                type="number"
                min={1}
                max={10}
                value={form.daily_limit}
                onChange={(e) => setForm({ ...form, daily_limit: Number(e.target.value) })}
                required
              />
            </label>
            {error ? <span className="error">{error}</span> : null}
            {success ? <span className="success">{success}</span> : null}
            <button className="btn" type="submit">
              Salvar instrutor
            </button>
          </form>

          <form className="card" onSubmit={handleUpdate}>
            <h3>Editar instrutor</h3>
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
                  Tipo de veiculo
                  <select
                    value={editForm.vehicle_type}
                    onChange={(e) =>
                      setEditForm({ ...editForm, vehicle_type: e.target.value as Instructor['vehicle_type'] })
                    }
                  >
                    <option value="carro">Carro</option>
                    <option value="moto">Moto</option>
                    <option value="onibus">Onibus</option>
                  </select>
                </label>
                <label>
                  Limite diario
                  <input
                    type="number"
                    min={1}
                    max={10}
                    value={editForm.daily_limit}
                    onChange={(e) => setEditForm({ ...editForm, daily_limit: Number(e.target.value) })}
                    required
                  />
                </label>
                <label>
                  Ativo
                  <select
                    value={editForm.active ? 'true' : 'false'}
                    onChange={(e) => setEditForm({ ...editForm, active: e.target.value === 'true' })}
                  >
                    <option value="true">Sim</option>
                    <option value="false">Nao</option>
                  </select>
                </label>
                <div className="row">
                  <button className="btn" type="submit">
                    Salvar
                  </button>
                  <button className="btn ghost" type="button" onClick={() => setEditing(null)}>
                    Cancelar
                  </button>
                </div>
              </>
            ) : (
              <p className="muted">Selecione um instrutor para editar.</p>
            )}
          </form>
        </div>

        <div className="card">
          <div className="table-header">
            <div>
              <h3>Instrutores</h3>
              <p className="muted">Gerencie sua equipe.</p>
            </div>
            <div className="chip-row">
              <input
                className="input-chip"
                placeholder="Buscar por nome ou CPF"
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
                  <th>Tipo</th>
                  <th>Limite</th>
                  <th>Status</th>
                  <th>Acoes</th>
                </tr>
              </thead>
              <tbody>
                {paged.map((inst) => (
                  <tr key={inst.id}>
                    <td>{inst.full_name}</td>
                    <td>{inst.cpf}</td>
                    <td>{inst.vehicle_type}</td>
                    <td>{inst.daily_limit}</td>
                    <td>{inst.active ? 'Ativo' : 'Inativo'}</td>
                    <td className="table-actions">
                      <button className="btn ghost" type="button" onClick={() => startEdit(inst)}>
                        Editar
                      </button>
                      <button className="btn btn-danger" type="button" onClick={() => handleDelete(inst.id)}>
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
