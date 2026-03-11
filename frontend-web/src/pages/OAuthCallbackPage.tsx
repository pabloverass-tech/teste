import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';

import { clearToken, setToken } from '../lib/auth';
import { useAuth } from '../lib/auth-context';

export default function OAuthCallbackPage() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { refresh } = useAuth();
  const [message, setMessage] = useState('Finalizando autenticacao...');

  useEffect(() => {
    const token = params.get('token');
    const error = params.get('error');

    if (error) {
      setMessage('Falha ao autenticar com Google.');
      clearToken();
      const timer = setTimeout(() => navigate('/login'), 1500);
      return () => clearTimeout(timer);
    }

    if (!token) {
      setMessage('Token nao encontrado na resposta do OAuth.');
      const timer = setTimeout(() => navigate('/login'), 1500);
      return () => clearTimeout(timer);
    }

    setToken(token);
    refresh()
      .then(() => navigate('/'))
      .catch(() => {
        clearToken();
        navigate('/login');
      });
  }, [navigate, params, refresh]);

  return (
    <section className="page">
      <div className="card">
        <h3>OAuth Google</h3>
        <p className="muted">{message}</p>
      </div>
    </section>
  );
}
