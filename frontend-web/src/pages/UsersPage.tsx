import { FormEvent, useEffect, useState } from 'react';

import { api } from '../lib/api';
import { Instructor, UserCreatePayload, UserListItem, UserRole, UserUpdatePayload } from '../types';

const defaultForm: UserCreatePayload = {
  username: '',
  password: '',
  role: 'admin',
  instructor_id: null,
  active: true,
};

export default function UsersPage() {
  const [users, setUsers] = useState<UserListItem[]>([]);
  const [instructors, setInstructors] = useState<Instructor[]>([]);
  const [form, setForm] = useState<UserCreatePayload>(defaultForm);
  const [editing, setEditing] = useState<UserListItem | null>(null);
  const [editForm, setEditForm] = useState<UserUpdatePayload>({ role: 'admin', instructor_id: null, active: true });
  const [editPassword, setEditPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [roleFilter, setRoleFilter] = useState<UserRole | 'all'>('all');
  const [statusFilter, setStatusFilter] = useState<'all' | 'active' | 'inactive'>('all');
  const [page, setPage] = useState(1);
  const pageSize = 8;

  async function loadUsers() {
    const response = await api.get<UserListItem[]>('/users');
    setUsers(response.data);
  }

  async function loadInstructors() {
    const response = await api.get<Instructor[]>('/registry/instructors');
    setInstructors(response.data);
  }

  useEffect(() => {
    Promise.all([loadUsers(), loadInstructors()]).catch(() =>
      setError('Nao foi possivel carregar usuarios ou instrutores.')
    );
  }, []);

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('/users', form);
      setSuccess('Usuario criado com sucesso.');
      setForm(defaultForm);
      await loadUsers();
    } catch {
      setError('Falha ao criar usuario. Verifique os dados e permissoes.');
    }
  }

  async function handleUpdate(event: FormEvent) {
    event.preventDefault();
    if (!editing) return;
    setError('');
    setSuccess('');
    try {
      await api.patch(`/users/${editing.username}`, editForm);
      if (editPassword) {
        await api.patch(`/users/${editing.username}/password`, { password: editPassword });
      }
      setSuccess(`Usuario ${editing.username} atualizado.`);
      setEditing(null);
      setEditPassword('');
      await loadUsers();
    } catch {
      setError('Falha ao atualizar usuario.');
    }
  }

  async function handleDelete(username: string) {
    setError('');
    setSuccess('');
    try {
      await api.delete(`/users/${username}`);
      setSuccess(`Usuario ${username} removido.`);
      await loadUsers();
    } catch {
      setError('Falha ao remover usuario.');
    }
  }

  async function handleToggleActive(user: UserListItem) {
    setError('');
    setSuccess('');
    try {
      await api.patch(`/users/${user.username}`, { active: !user.active });
      setSuccess(`Usuario ${user.username} ${user.active ? 'inativado' : 'ativado'}.`);
      await loadUsers();
    } catch {
      setError('Falha ao atualizar status do usuario.');
    }
  }

  function startEdit(user: UserListItem) {
    setEditing(user);
    setEditForm({
      role: user.role,
      instructor_id: user.instructor_id,
      active: user.active,
    });
    setEditPassword('');
  }

  const filtered = users.filter((user) => {
    const target = `${user.username} ${user.role} ${user.instructor_id ?? ''}`.toLowerCase();
    const matchesQuery = target.includes(query.toLowerCase());
    const matchesRole = roleFilter === 'all' || user.role === roleFilter;
    const matchesStatus =
      statusFilter === 'all' || (statusFilter === 'active' ? user.active : !user.active);
    return matchesQuery && matchesRole && matchesStatus;
  });
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);
  const activeCount = users.filter((user) => user.active).length;
  const editRole = editForm.role ?? 'admin';
  const editActive = editForm.active ?? true;

  return (
    <section className="page">
      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Usuarios ativos</div>
          <strong>{activeCount}</strong>
          <span className="badge">Base operacional</span>
        </article>
        <article className="card stat-card accent">
          <div className="stat-title">Instrutores cadastrados</div>
          <strong>{instructors.length}</strong>
          <span className="badge success">Disponiveis</span>
        </article>
        <article className="card stat-card warn">
          <div className="stat-title">Inativos</div>
          <strong>{users.length - activeCount}</strong>
          <span className="badge warning">Acesso bloqueado</span>
        </article>
      </div>

      <div className="grid-2">
        <div className="stack">
          <form className="card" onSubmit={handleCreate}>
            <h3>Novo usuario</h3>
            <p className="muted">Crie perfis admin ou instrutor com senha inicial.</p>
            <label>
              Usuario
              <input
                value={form.username}
                onChange={(e) => setForm({ ...form, username: e.target.value })}
                required
              />
            </label>
            <label>
              Senha inicial
              <input
                type="password"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                required
              />
            </label>
            <label>
              Perfil
              <select
                value={form.role}
                onChange={(e) =>
                  setForm({
                    ...form,
                    role: e.target.value as UserCreatePayload['role'],
                    instructor_id: e.target.value === 'instructor' ? form.instructor_id : null,
                  })
                }
              >
                <option value="admin">Admin</option>
                <option value="instructor">Instrutor</option>
              </select>
            </label>
            <label>
              Instrutor vinculado
              <select
                value={form.instructor_id ?? ''}
                onChange={(e) =>
                  setForm({
                    ...form,
                    instructor_id: e.target.value ? e.target.value : null,
                  })
                }
                disabled={form.role !== 'instructor'}
              >
                <option value="">Selecione</option>
                {instructors.map((inst) => (
                  <option key={inst.id} value={inst.id}>
                    {inst.full_name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Status
              <select
                value={form.active ? 'true' : 'false'}
                onChange={(e) => setForm({ ...form, active: e.target.value === 'true' })}
              >
                <option value="true">Ativo</option>
                <option value="false">Inativo</option>
              </select>
            </label>
            {error ? <span className="error">{error}</span> : null}
            {success ? <span className="success">{success}</span> : null}
            <button className="btn" type="submit">
              Criar usuario
            </button>
          </form>

          <form className="card" onSubmit={handleUpdate}>
            <h3>Editar usuario</h3>
            {editing ? (
              <>
                <p className="muted">Ajuste perfil e vinculo do usuario selecionado.</p>
                <label>
                  Usuario
                  <input value={editing.username} disabled />
                </label>
                <label>
                  Perfil
                  <select
                    value={editRole}
                    onChange={(e) =>
                      setEditForm({
                        ...editForm,
                        role: e.target.value as UserUpdatePayload['role'],
                        instructor_id: e.target.value === 'instructor' ? editForm.instructor_id : null,
                      })
                    }
                  >
                    <option value="admin">Admin</option>
                    <option value="instructor">Instrutor</option>
                  </select>
                </label>
                <label>
                  Instrutor vinculado
                  <select
                    value={editForm.instructor_id ?? ''}
                    onChange={(e) =>
                      setEditForm({
                        ...editForm,
                        instructor_id: e.target.value ? e.target.value : null,
                      })
                    }
                    disabled={editRole !== 'instructor'}
                  >
                    <option value="">Selecione</option>
                    {instructors.map((inst) => (
                      <option key={inst.id} value={inst.id}>
                        {inst.full_name}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Status
                  <select
                    value={editActive ? 'true' : 'false'}
                    onChange={(e) => setEditForm({ ...editForm, active: e.target.value === 'true' })}
                  >
                    <option value="true">Ativo</option>
                    <option value="false">Inativo</option>
                  </select>
                </label>
                <label>
                  Nova senha (opcional)
                  <input
                    type="password"
                    value={editPassword}
                    onChange={(e) => setEditPassword(e.target.value)}
                    placeholder="Definir senha temporaria"
                  />
                </label>
                <div className="row">
                  <button className="btn" type="submit">
                    Salvar ajustes
                  </button>
                  <button className="btn ghost" type="button" onClick={() => setEditing(null)}>
                    Cancelar
                  </button>
                </div>
              </>
            ) : (
              <p className="muted">Selecione um usuario na tabela para editar.</p>
            )}
          </form>
        </div>

        <div className="card">
          <div className="table-header">
            <div>
              <h3>Lista de usuarios</h3>
              <p className="muted">Acesso e perfis cadastrados.</p>
            </div>
            <div className="chip-row">
              <input
                className="input-chip"
                placeholder="Buscar por usuario"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setPage(1);
                }}
              />
              <select
                className="input-chip"
                value={roleFilter}
                onChange={(e) => {
                  setRoleFilter(e.target.value as UserRole | 'all');
                  setPage(1);
                }}
              >
                <option value="all">Todos perfis</option>
                <option value="admin">Admins</option>
                <option value="instructor">Instrutores</option>
              </select>
              <select
                className="input-chip"
                value={statusFilter}
                onChange={(e) => {
                  setStatusFilter(e.target.value as 'all' | 'active' | 'inactive');
                  setPage(1);
                }}
              >
                <option value="all">Todos status</option>
                <option value="active">Ativos</option>
                <option value="inactive">Inativos</option>
              </select>
            </div>
          </div>
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Usuario</th>
                  <th>Perfil</th>
                  <th>Status</th>
                  <th>Instrutor</th>
                  <th>Acoes</th>
                </tr>
              </thead>
              <tbody>
                {paged.map((user) => (
                  <tr key={user.username}>
                    <td>{user.username}</td>
                    <td>{user.role === 'admin' ? 'Admin' : 'Instrutor'}</td>
                    <td>
                      <span className={`status ${user.active ? 'success' : 'danger'}`}>
                        {user.active ? 'Ativo' : 'Inativo'}
                      </span>
                    </td>
                    <td>{user.instructor_id ?? '-'}</td>
                    <td className="table-actions">
                      <button className="btn ghost" type="button" onClick={() => startEdit(user)}>
                        Editar
                      </button>
                      <button className="btn ghost" type="button" onClick={() => handleToggleActive(user)}>
                        {user.active ? 'Inativar' : 'Ativar'}
                      </button>
                      <button
                        className="btn btn-danger"
                        type="button"
                        onClick={() => handleDelete(user.username)}
                      >
                        Remover
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {paged.length === 0 ? <p className="muted">Nenhum usuario encontrado.</p> : null}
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
