import { useEffect, useState } from 'react';

import { api } from '../lib/api';
import { DashboardData } from '../types';

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    async function load() {
      try {
        const response = await api.get<DashboardData>('/reports/dashboard');
        setData(response.data);
      } catch {
        setError('Não foi possível carregar dashboard. Use usuário admin.');
      }
    }

    void load();
  }, []);

  if (error) {
    return <div className="card error">{error}</div>;
  }

  if (!data) {
    return <div className="card">Carregando dashboard...</div>;
  }

  const total = Math.max(data.total_lessons_today, 1);
  const finishedPct = Math.round((data.finished_today / total) * 100);
  const pendingPct = Math.round((data.pending_today / total) * 100);

  return (
    <section className="page">
      <div className="card hero">
        <div>
          <p className="eyebrow">Resumo do dia</p>
          <h3>Dashboard operacional</h3>
          <p className="muted">
            Monitoramento em tempo real das aulas, instrutores ativos e filas de espera.
          </p>
        </div>
        <div className="hero-actions">
          <button className="btn ghost" type="button">
            Gerar relatorio
          </button>
          <button className="btn" type="button">
            Abrir agenda
          </button>
        </div>
      </div>

      <div className="stat-grid">
        <article className="card stat-card">
          <div className="stat-title">Total de aulas (hoje)</div>
          <strong>{data.total_lessons_today}</strong>
          <span className="badge">Meta diaria</span>
        </article>
        <article className="card stat-card accent">
          <div className="stat-title">Finalizadas</div>
          <strong>{data.finished_today}</strong>
          <span className="badge success">{finishedPct}% concluido</span>
        </article>
        <article className="card stat-card warn">
          <div className="stat-title">Pendentes</div>
          <strong>{data.pending_today}</strong>
          <span className="badge warning">{pendingPct}% em analise</span>
        </article>
        <article className="card stat-card dark">
          <div className="stat-title">Instrutores ativos</div>
          <strong>{data.active_instructors}</strong>
          <span className="badge">Escala do dia</span>
        </article>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Fluxo do dia</h3>
          <div className="progress-list">
            <div className="progress-row">
              <span>Aulas concluidas</span>
              <div className="progress-bar">
                <span style={{ width: `${finishedPct}%` }} />
              </div>
              <strong>{finishedPct}%</strong>
            </div>
            <div className="progress-row">
              <span>Aulas pendentes</span>
              <div className="progress-bar warning">
                <span style={{ width: `${pendingPct}%` }} />
              </div>
              <strong>{pendingPct}%</strong>
            </div>
          </div>
          <p className="muted">
            Use o painel de aulas para validar pendencias e ajustar reposicao.
          </p>
        </div>

        <div className="card">
          <h3>Atividades recentes</h3>
          <ul className="timeline">
            <li>
              <span className="dot success" />
              Aula finalizada e debitada automaticamente.
            </li>
            <li>
              <span className="dot warning" />
              Pendencia de GPS detectada para instrutor.
            </li>
            <li>
              <span className="dot" />
              Novo aluno cadastrado para categoria AB.
            </li>
          </ul>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Indicadores semanais</h3>
          <div className="chart">
            <div className="chart-bar" style={{ ['--value' as string]: '68%' }}>
              <span>Seg</span>
            </div>
            <div className="chart-bar" style={{ ['--value' as string]: '42%' }}>
              <span>Ter</span>
            </div>
            <div className="chart-bar" style={{ ['--value' as string]: '78%' }}>
              <span>Qua</span>
            </div>
            <div className="chart-bar" style={{ ['--value' as string]: '55%' }}>
              <span>Qui</span>
            </div>
            <div className="chart-bar" style={{ ['--value' as string]: '90%' }}>
              <span>Sex</span>
            </div>
          </div>
          <p className="muted">Percentual de aulas concluidas por dia.</p>
        </div>

        <div className="card soft">
          <h3>Atividades em foco</h3>
          <div className="activity-list">
            <div className="activity-item">
              <strong>Lista de espera</strong>
              <span>3 alunos aguardando vaga.</span>
            </div>
            <div className="activity-item">
              <strong>Instrutores ativos</strong>
              <span>4 disponiveis hoje.</span>
            </div>
            <div className="activity-item">
              <strong>Saldo critico</strong>
              <span>2 alunos com saldo baixo.</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
