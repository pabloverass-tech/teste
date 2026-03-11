import { Link, useLocation, useNavigate } from 'react-router-dom';

import { clearToken } from '../lib/auth';
import { useAuth } from '../lib/auth-context';

interface LayoutProps {
  children: React.ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout: authLogout } = useAuth();
  const pageTitles: Record<string, { title: string; subtitle: string }> = {
    '/': { title: 'Dashboard', subtitle: 'Panorama operacional da autoescola' },
    '/students': { title: 'Alunos', subtitle: 'Cadastro e saldo de aulas' },
    '/instructors': { title: 'Instrutores', subtitle: 'Gestao de equipe e limites' },
    '/vehicles': { title: 'Veiculos', subtitle: 'Controle de frota' },
    '/lessons': { title: 'Aulas', subtitle: 'Agenda e andamento das aulas' },
    '/users': { title: 'Usuarios', subtitle: 'Gestao de acessos e perfis' },
    '/reports': { title: 'Relatorios', subtitle: 'Indicadores e desempenho' },
    '/account': { title: 'Conta', subtitle: 'Preferencias e seguranca' },
  };
  const page = pageTitles[location.pathname] ?? {
    title: 'Destack',
    subtitle: 'Gestao da autoescola',
  };

  function logout() {
    clearToken();
    authLogout();
    navigate('/login');
  }

  return (
    <div className="app-shell">
      <div className="ambient orb orb-1" aria-hidden="true" />
      <div className="ambient orb orb-2" aria-hidden="true" />
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">D</div>
          <div>
            <h1>Destack</h1>
            <p>Autoescola</p>
          </div>
        </div>
        <div className="sidebar-section">
          <span className="sidebar-label">Navegacao</span>
          <nav>
            {user?.role === 'admin' ? (
              <>
                <Link className={location.pathname === '/' ? 'active' : ''} to="/">
                  Dashboard
                </Link>
                <Link className={location.pathname === '/students' ? 'active' : ''} to="/students">
                  Alunos
                </Link>
                <Link className={location.pathname === '/instructors' ? 'active' : ''} to="/instructors">
                  Instrutores
                </Link>
                <Link className={location.pathname === '/vehicles' ? 'active' : ''} to="/vehicles">
                  Veiculos
                </Link>
                <Link className={location.pathname === '/users' ? 'active' : ''} to="/users">
                  Usuarios
                </Link>
                <Link className={location.pathname === '/reports' ? 'active' : ''} to="/reports">
                  Relatorios
                </Link>
              </>
            ) : null}
            <Link className={location.pathname === '/lessons' ? 'active' : ''} to="/lessons">
              Aulas
            </Link>
            <Link className={location.pathname === '/account' ? 'active' : ''} to="/account">
              Minha conta
            </Link>
          </nav>
        </div>
        <div className="sidebar-card">
          <h3>Indicadores</h3>
          <p>Banco online e sincronizado.</p>
          <div className="pill success">API ativa</div>
        </div>
        <button className="btn btn-danger" onClick={logout} type="button">
          Sair
        </button>
      </aside>
      <main className="content">
        <header className="topbar">
          <div>
            <p className="eyebrow">{page.subtitle}</p>
            <h2>{page.title}</h2>
          </div>
          <div className="topbar-actions">
            <div className="user-chip">
              <div>
                <strong>{user?.username ?? 'Usuario'}</strong>
                <span>{user?.role === 'admin' ? 'Administrador' : 'Instrutor'}</span>
              </div>
              <span className={`status-dot ${user?.active ? 'success' : 'danger'}`}>
                {user?.active ? 'Ativo' : 'Inativo'}
              </span>
            </div>
            <div className="search">
              <input type="search" placeholder="Buscar aluno, instrutor, RENACH..." />
            </div>
            <Link className="btn ghost" to="/lessons">
              Nova aula
            </Link>
          </div>
        </header>
        <div className="content-grid">
          <div className="content-main">{children}</div>
          <aside className="content-aside">
            <div className="card soft">
              <h3>Atalhos</h3>
              <div className="chip-row">
                <Link className="chip" to="/students">
                  Novo aluno
                </Link>
                <Link className="chip" to="/lessons">
                  Agenda
                </Link>
                <Link className="chip" to="/">
                  Relatorios
                </Link>
              </div>
            </div>
            <div className="card">
              <h3>Alertas rapidos</h3>
              <ul className="list">
                <li>Verifique aulas pendentes do dia.</li>
                <li>Atualize saldo de alunos com aulas concluidas.</li>
                <li>Revise instrutores ativos por categoria.</li>
              </ul>
            </div>
            <div className="card emphasis">
              <h3>Suporte</h3>
              <p>Central disponivel para ajustes de agenda e acesso.</p>
              <button className="btn" type="button">
                Abrir chamado
              </button>
            </div>
          </aside>
        </div>
      </main>
    </div>
  );
}
