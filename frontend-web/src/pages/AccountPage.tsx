import { FormEvent, useState } from 'react';

import { api } from '../lib/api';
import { useAuth } from '../lib/auth-context';

export default function AccountPage() {
  const { user } = useAuth();
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleChangePassword(event: FormEvent) {
    event.preventDefault();
    setError('');
    setSuccess('');

    if (!currentPassword || !newPassword) {
      setError('Preencha a senha atual e a nova senha.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setError('A confirmacao da senha nao confere.');
      return;
    }

    setLoading(true);
    try {
      await api.patch('/users/me/password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setSuccess('Senha atualizada com sucesso.');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch {
      setError('Falha ao atualizar senha. Verifique a senha atual.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page">
      <div className="card hero">
        <div>
          <p className="eyebrow">Conta</p>
          <h3>Preferencias de acesso</h3>
          <p className="muted">Atualize sua senha e acompanhe o status do usuario.</p>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Perfil</h3>
          <div className="profile-grid">
            <div>
              <span className="muted">Usuario</span>
              <strong>{user?.username ?? '-'}</strong>
            </div>
            <div>
              <span className="muted">Perfil</span>
              <strong>{user?.role === 'admin' ? 'Administrador' : 'Instrutor'}</strong>
            </div>
            <div>
              <span className="muted">Status</span>
              <span className={`status ${user?.active ? 'success' : 'danger'}`}>
                {user?.active ? 'Ativo' : 'Inativo'}
              </span>
            </div>
            <div>
              <span className="muted">Instrutor</span>
              <strong>{user?.instructor_id ?? '-'}</strong>
            </div>
          </div>
        </div>

        <form className="card" onSubmit={handleChangePassword}>
          <h3>Trocar senha</h3>
          <p className="muted">Use uma senha forte e nao compartilhe seus dados.</p>
          <label>
            Senha atual
            <input
              type="password"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              required
            />
          </label>
          <label>
            Nova senha
            <input
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
            />
          </label>
          <label>
            Confirmar nova senha
            <input
              type="password"
              value={confirmPassword}
              onChange={(e) => setConfirmPassword(e.target.value)}
              required
            />
          </label>
          {error ? <span className="error">{error}</span> : null}
          {success ? <span className="success">{success}</span> : null}
          <button className="btn" type="submit" disabled={loading}>
            {loading ? 'Salvando...' : 'Atualizar senha'}
          </button>
        </form>
      </div>
    </section>
  );
}
