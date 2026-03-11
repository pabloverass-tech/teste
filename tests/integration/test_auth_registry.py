"""Testes de integração para autenticação e cadastros."""

import pytest


@pytest.mark.integration
def test_login_and_me(client, make_auth_header) -> None:
    """Faz login e consulta perfil do usuário autenticado."""
    token = make_auth_header('admin', 'admin123')
    me = client.get('/api/v1/auth/me', headers=token)

    assert me.status_code == 200
    assert me.json()['role'] == 'admin'


@pytest.mark.integration
def test_registry_student_admin_only(client, make_auth_header) -> None:
    """Instrutor não pode cadastrar aluno; admin pode."""
    admin = make_auth_header('admin', 'admin123')
    instructor = make_auth_header('instrutor', 'instrutor123')

    payload = {
        'full_name': 'Maria da Silva',
        'cpf': '12345678901',
        'phone': '85999999999',
        'category': 'B',
        'renach': 'RENACH001',
        'contracted_lessons': 20,
    }

    forbidden = client.post('/api/v1/registry/students', json=payload, headers=instructor)
    assert forbidden.status_code == 403

    created = client.post('/api/v1/registry/students', json=payload, headers=admin)
    assert created.status_code == 200
    assert created.json()['lesson_balance'] == 20
