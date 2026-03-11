# Destack Autoescola API (FastAPI + PostgreSQL)

API para gestão da autoescola com arquitetura em camadas e persistência real no PostgreSQL.

## Arquitetura

- `domain`: entidades e enums de negócio.
- `application`: regras de negócio e contratos de repositório.
- `infrastructure`: SQLAlchemy (modelos, sessão, repositórios) + bootstrap.
- `api`: rotas HTTP, schemas e autorização.
- `alembic`: versionamento do schema de banco.

## Tecnologias

- FastAPI
- SQLAlchemy 2
- PostgreSQL (`psycopg`)
- Alembic
- JWT (`python-jose`)

## Regras de negócio implementadas

- Limite máximo de 10 aulas por dia por instrutor.
- Bloqueio de agendamento no intervalo 12:00–14:00.
- Aula validada apenas com facial início + facial fim.
- Aula sem GPS válido fica `pendente`.
- Débito do saldo do aluno apenas para aula validada.
- Substituição por lista de espera não debita o aluno faltante original.

## Configuração

Crie um `.env` na raiz:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/destack
JWT_SECRET=change-this-secret
AUTO_CREATE_SCHEMA=false
PASSWORD_HASH_SCHEME=bcrypt
FRONTEND_APP_URL=http://localhost:5173
GOOGLE_CLIENT_ID=seu-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=seu-client-secret
GOOGLE_REDIRECT_URI=http://127.0.0.1:8000/api/v1/auth/google/callback
GOOGLE_ALLOWED_DOMAINS=
GOOGLE_ALLOWED_EMAILS=
```

Opção de hash:
- `PASSWORD_HASH_SCHEME`: algoritmo do `passlib` para hash de senhas. Ex.: `bcrypt` (padrão) ou `pbkdf2_sha256` (útil em ambientes de teste).

OAuth Google:
- `GOOGLE_CLIENT_ID` e `GOOGLE_CLIENT_SECRET`: credenciais do Google OAuth.
- `GOOGLE_REDIRECT_URI`: callback do backend (`/api/v1/auth/google/callback`).
- `FRONTEND_APP_URL`: URL base do frontend para redirecionamento após login.
- `GOOGLE_ALLOWED_DOMAINS`: lista de domínios permitidos (separados por vírgula).
- `GOOGLE_ALLOWED_EMAILS`: lista de e-mails permitidos (separados por vírgula).

## Executar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
alembic upgrade head
uvicorn src.main:app --reload
```

Swagger: `http://127.0.0.1:8000/docs`

## Frontend separado

O frontend web está em `frontend-web/` e consome esta API.

```bash
cd frontend-web
cp .env.example .env
npm install
npm run dev
```

URL padrão frontend: `http://localhost:5173`  
URL padrão API no frontend: `http://127.0.0.1:8000/api/v1`

## Seed inicial

No startup, a API tenta garantir os usuários padrão:

- `admin` / `admin123`
- `instrutor` / `instrutor123`

Se o schema ainda não existir, rode antes `alembic upgrade head`.

## Estrutura de migração

- Config Alembic: `alembic.ini`, `alembic/env.py`
- Migração inicial: `alembic/versions/20260309_0001_initial_schema.py`

## Ambientes de teste

Arquivo de ambiente para testes: `.env.test` (SQLite isolado para teste automatizado).

- Unitário:
```bash
pytest -m unit
```
- Integração:
```bash
pytest -m integration
```
- E2E (fluxo ponta a ponta):
```bash
pytest -m e2e
```
- Tudo:
```bash
pytest
```

As fixtures de teste criam e limpam o banco automaticamente em `tests/conftest.py`.

## Documentação dos endpoints

- Swagger/OpenAPI: `http://127.0.0.1:8000/docs`
- Descrição funcional detalhada por endpoint: `docs/endpoints.md`
