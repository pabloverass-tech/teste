import { FormEvent, useEffect, useState } from 'react';

import { api } from '../lib/api';
import { downloadCsv } from '../lib/csv';
import { Vehicle } from '../types';

const defaultForm: Omit<Vehicle, 'id'> = {
  plate: '',
  vehicle_type: 'carro',
  category: 'B',
  active: true,
};

export default function VehiclesPage() {
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [form, setForm] = useState(defaultForm);
  const [editing, setEditing] = useState<Vehicle | null>(null);
  const [editForm, setEditForm] = useState<Vehicle | null>(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [query, setQuery] = useState('');
  const [page, setPage] = useState(1);
  const pageSize = 6;

  async function loadVehicles() {
    const response = await api.get<Vehicle[]>('/registry/vehicles');
    setVehicles(response.data);
  }

  useEffect(() => {
    void loadVehicles().catch(() => setError('Nao foi possivel carregar veiculos.'));
  }, []);

  async function handleCreate(event: FormEvent) {
    event.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('/registry/vehicles', form);
      setForm(defaultForm);
      setSuccess('Veiculo criado com sucesso.');
      await loadVehicles();
    } catch {
      setError('Falha ao criar veiculo.');
    }
  }

  async function handleUpdate(event: FormEvent) {
    event.preventDefault();
    if (!editing || !editForm) return;
    setError('');
    setSuccess('');
    try {
      await api.patch(`/registry/vehicles/${editing.id}`, {
        plate: editForm.plate,
        vehicle_type: editForm.vehicle_type,
        category: editForm.category,
        active: editForm.active,
      });
      setSuccess('Veiculo atualizado.');
      setEditing(null);
      setEditForm(null);
      await loadVehicles();
    } catch {
      setError('Falha ao atualizar veiculo.');
    }
  }

  async function handleDelete(vehicleId: string) {
    setError('');
    setSuccess('');
    try {
      await api.delete(`/registry/vehicles/${vehicleId}`);
      setSuccess('Veiculo removido.');
      await loadVehicles();
    } catch {
      setError('Falha ao remover veiculo.');
    }
  }

  function exportCsv() {
    const rows = filtered.map((vehicle) => ({
      id: vehicle.id,
      plate: vehicle.plate,
      vehicle_type: vehicle.vehicle_type,
      category: vehicle.category,
      active: vehicle.active,
    }));
    downloadCsv('veiculos.csv', rows);
  }

  function startEdit(vehicle: Vehicle) {
    setEditing(vehicle);
    setEditForm({ ...vehicle });
  }

  const filtered = vehicles.filter((vehicle) => {
    const target = `${vehicle.plate} ${vehicle.vehicle_type} ${vehicle.category}`.toLowerCase();
    return target.includes(query.toLowerCase());
  });
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const paged = filtered.slice((page - 1) * pageSize, page * pageSize);

  return (
    <section className="page">
      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Veiculos</div>
          <strong>{vehicles.length}</strong>
          <span className="badge">Frota</span>
        </article>
      </div>

      <div className="grid-2">
        <div className="stack">
          <form className="card" onSubmit={handleCreate}>
            <h3>Novo veiculo</h3>
            <label>
              Placa
              <input value={form.plate} onChange={(e) => setForm({ ...form, plate: e.target.value })} required />
            </label>
            <label>
              Tipo
              <select
                value={form.vehicle_type}
                onChange={(e) => setForm({ ...form, vehicle_type: e.target.value as Vehicle['vehicle_type'] })}
              >
                <option value="carro">Carro</option>
                <option value="moto">Moto</option>
                <option value="onibus">Onibus</option>
              </select>
            </label>
            <label>
              Categoria
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value as Vehicle['category'] })}
              >
                <option value="A">A</option>
                <option value="B">B</option>
                <option value="AB">AB</option>
                <option value="D">D</option>
              </select>
            </label>
            {error ? <span className="error">{error}</span> : null}
            {success ? <span className="success">{success}</span> : null}
            <button className="btn" type="submit">
              Salvar veiculo
            </button>
          </form>

          <form className="card" onSubmit={handleUpdate}>
            <h3>Editar veiculo</h3>
            {editing && editForm ? (
              <>
                <label>
                  Placa
                  <input
                    value={editForm.plate}
                    onChange={(e) => setEditForm({ ...editForm, plate: e.target.value })}
                    required
                  />
                </label>
                <label>
                  Tipo
                  <select
                    value={editForm.vehicle_type}
                    onChange={(e) => setEditForm({ ...editForm, vehicle_type: e.target.value as Vehicle['vehicle_type'] })}
                  >
                    <option value="carro">Carro</option>
                    <option value="moto">Moto</option>
                    <option value="onibus">Onibus</option>
                  </select>
                </label>
                <label>
                  Categoria
                  <select
                    value={editForm.category}
                    onChange={(e) => setEditForm({ ...editForm, category: e.target.value as Vehicle['category'] })}
                  >
                    <option value="A">A</option>
                    <option value="B">B</option>
                    <option value="AB">AB</option>
                    <option value="D">D</option>
                  </select>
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
              <p className="muted">Selecione um veiculo para editar.</p>
            )}
          </form>
        </div>

        <div className="card">
          <div className="table-header">
            <div>
              <h3>Frota</h3>
              <p className="muted">Controle de veiculos.</p>
            </div>
            <div className="chip-row">
              <input
                className="input-chip"
                placeholder="Buscar por placa ou categoria"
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
                  <th>Placa</th>
                  <th>Tipo</th>
                  <th>Categoria</th>
                  <th>Status</th>
                  <th>Acoes</th>
                </tr>
              </thead>
              <tbody>
                {paged.map((vehicle) => (
                  <tr key={vehicle.id}>
                    <td>{vehicle.plate}</td>
                    <td>{vehicle.vehicle_type}</td>
                    <td>{vehicle.category}</td>
                    <td>{vehicle.active ? 'Ativo' : 'Inativo'}</td>
                    <td className="table-actions">
                      <button className="btn ghost" type="button" onClick={() => startEdit(vehicle)}>
                        Editar
                      </button>
                      <button className="btn btn-danger" type="button" onClick={() => handleDelete(vehicle.id)}>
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
