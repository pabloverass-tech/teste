"""Teste e2e: fluxo completo de uma aula prática."""

from datetime import datetime

import pytest


@pytest.mark.e2e
def test_full_lesson_flow_with_balance_debit(client, make_auth_header) -> None:
    """Executa fluxo completo e valida débito de saldo ao final."""
    # 1) Login com perfis necessários.
    admin = make_auth_header('admin', 'admin123')
    instructor_token = make_auth_header('instrutor', 'instrutor123')

    # 2) Cria aluno e veículo para o cenário.
    student = client.post(
        '/api/v1/registry/students',
        headers=admin,
        json={
            'full_name': 'Aluno Fluxo',
            'cpf': '98765432100',
            'phone': '85988887777',
            'category': 'B',
            'renach': 'RENACHFLOW1',
            'contracted_lessons': 5,
        },
    ).json()

    vehicle = client.post(
        '/api/v1/registry/vehicles',
        headers=admin,
        json={
            'plate': 'XYZ1234',
            'vehicle_type': 'carro',
            'category': 'B',
        },
    ).json()

    # 3) Descobre qual é o instructor_id do usuário instrutor logado.
    me = client.get('/api/v1/auth/me', headers=instructor_token).json()
    instructor_id = me['instructor_id']

    # 4) Agenda aula.
    schedule = client.post(
        '/api/v1/lessons',
        headers=instructor_token,
        json={
            'instructor_id': instructor_id,
            'student_id': student['id'],
            'vehicle_id': vehicle['id'],
            'start_time': datetime(2026, 3, 10, 9, 0).isoformat(),
        },
    )
    assert schedule.status_code == 200
    lesson = schedule.json()

    # 5) Inicia aula com facial de início ok.
    started = client.post(
        f"/api/v1/lessons/{lesson['id']}/start",
        headers=instructor_token,
        json={'success': True},
    )
    assert started.status_code == 200

    # 6) Envia ponto GPS intermediário.
    gps = client.post(
        f"/api/v1/lessons/{lesson['id']}/gps",
        headers=instructor_token,
        json={'lat': -3.7319, 'lng': -38.5267},
    )
    assert gps.status_code == 200

    # 7) Finaliza aula com facial final ok.
    finished = client.post(
        f"/api/v1/lessons/{lesson['id']}/finish",
        headers=instructor_token,
        json={'success': True},
    )
    assert finished.status_code == 200
    assert finished.json()['status'] == 'finalizada'

    # 8) Confirma em relatório que saldo foi debitado.
    report = client.get(f"/api/v1/reports/students/{student['id']}", headers=admin)
    assert report.status_code == 200
    data = report.json()
    assert data['lesson_balance'] == 4
    assert data['total_validated_lessons'] == 1
