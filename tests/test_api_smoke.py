"""Teste de fumaça: valida se API está no ar."""


def test_health(client) -> None:
    """`/health` deve responder 200 e status ok."""
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}
