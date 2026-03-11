import { FormEvent, useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

import { API_URL } from '../lib/api';
import { useAuth } from '../lib/auth-context';

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [username, setUsername] = useState('admin');
  const [password, setPassword] = useState('admin123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const googleLoginUrl = `${API_URL}/auth/google/login`;
  const [params] = useSearchParams();

  useEffect(() => {
    const oauthError = params.get('error');
    if (!oauthError) return;
    setError('Falha ao autenticar com Google.');
  }, [params]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(username, password);
      navigate('/');
    } catch {
      setError('Usuário ou senha inválidos');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="login-wrapper">
      <div className="ambient orb orb-3" aria-hidden="true" />
      <div className="login-shell">
        <div className="login-panel">
          <div className="brand">
            <div className="brand-mark">D</div>
            <div>
              <h1>Destack</h1>
              <p>Autoescola</p>
            </div>
          </div>
          <h2>Bem-vindo ao painel</h2>
          <p>
            Controle completo das aulas, instrutores e alunos em um unico lugar.
          </p>
          <div className="login-metrics">
            <div>
              <strong>+120</strong>
              <span>Alunos ativos</span>
            </div>
            <div>
              <strong>24h</strong>
              <span>Suporte operacional</span>
            </div>
          </div>
        </div>

        <form className="card login-card" onSubmit={handleSubmit}>
          <h2>Acesso Destack</h2>
          <p>Entre com usuario e senha para acessar o painel.</p>
          <label>
            Usuario
            <input value={username} onChange={(e) => setUsername(e.target.value)} required />
          </label>
          <label>
            Senha
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
          {error ? <span className="error">{error}</span> : null}
          <button className="btn" type="submit" disabled={loading}>
            {loading ? 'Entrando...' : 'Entrar'}
          </button>
          <button
            className="btn ghost google"
            type="button"
            onClick={() => window.location.assign(googleLoginUrl)}
          >
            Entrar com Google
          </button>
          <div className="login-foot">
            <span>Use admin/admin123 ou admin2/admin123.</span>
          </div>
        </form>
      </div>
    </div>
  );
}
