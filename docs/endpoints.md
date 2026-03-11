# Documentação Funcional dos Endpoints

## Auth

- `POST /api/v1/auth/login`
  - Deve validar usuário/senha.
  - Deve retornar JWT (`access_token`) para autenticação das rotas protegidas.

- `GET /api/v1/auth/me`
  - Deve retornar o usuário autenticado no token.
  - Deve informar perfil (`admin` ou `instructor`) e `instructor_id` quando aplicável.
  - Deve incluir status `active`.

- `GET /api/v1/auth/google/login`
  - Deve redirecionar para consentimento do Google OAuth.

- `GET /api/v1/auth/google/callback`
  - Deve validar o login do Google e redirecionar o usuário com JWT para o frontend.

## Usuários (admin)

- `GET /api/v1/users`
  - Deve listar usuários.
  - Deve aceitar filtros por `role`, `active` e `instructor_id`.

- `POST /api/v1/users`
  - Deve criar usuário admin ou instrutor.
  - Deve permitir criação já inativa via `active=false`.

- `PATCH /api/v1/users/{username}`
  - Deve atualizar perfil, vínculo e status (`active`).
  - Não deve permitir inativar o usuário `admin`.

- `PATCH /api/v1/users/{username}/password`
  - Deve atualizar a senha de qualquer usuário (admin).

- `DELETE /api/v1/users/{username}`
  - Deve remover usuário (exceto `admin`).

## Usuários (self)

- `PATCH /api/v1/users/me/password`
  - Deve permitir troca de senha pelo próprio usuário (exige senha atual).

## Cadastros (admin)

- `POST /api/v1/registry/students`
  - Deve cadastrar aluno com dados obrigatórios.
  - Deve iniciar `lesson_balance` com o valor de `contracted_lessons`.

- `GET /api/v1/registry/students`
  - Deve listar alunos com saldo atual.

- `POST /api/v1/registry/instructors`
  - Deve cadastrar instrutor.
  - Deve impedir limite diário acima de 10 aulas.

- `GET /api/v1/registry/instructors`
  - Deve listar instrutores e seus limites/status.

- `POST /api/v1/registry/vehicles`
  - Deve cadastrar veículo com tipo, placa e categoria.

- `GET /api/v1/registry/vehicles`
  - Deve listar veículos cadastrados.

## Agenda

- `POST /api/v1/lessons`
  - Deve agendar aula de 50 minutos.
  - Deve bloquear horários inválidos (antes de 07:00 e intervalo 12:00–14:00).
  - Deve aplicar limite diário por instrutor.

- `GET /api/v1/lessons`
  - Admin: deve listar todas as aulas.
  - Instrutor: deve listar apenas aulas próprias.

- `POST /api/v1/lessons/{lesson_id}/start`
  - Deve iniciar aula e registrar validação facial inicial.

- `POST /api/v1/lessons/{lesson_id}/gps`
  - Deve registrar ponto de GPS durante a aula.

- `POST /api/v1/lessons/{lesson_id}/finish`
  - Deve registrar validação facial final.
  - Deve finalizar como `finalizada` apenas com facial início/fim + GPS válido.
  - Deve marcar como `pendente` quando não validar regras.
  - Deve debitar saldo somente quando a aula for validada.

## Lista de Espera (admin)

- `POST /api/v1/waitlist`
  - Deve adicionar aluno na lista de espera.

- `GET /api/v1/waitlist`
  - Deve listar fila por ordem de entrada.

- `POST /api/v1/waitlist/allocate/{original_lesson_id}/{entry_id}`
  - Deve criar aula substituta para vaga de falta.
  - Não deve debitar saldo do aluno faltante original.

## Relatórios (admin)

- `GET /api/v1/reports/dashboard`
  - Deve retornar visão diária (total, finalizadas, pendentes, instrutores ativos).

- `GET /api/v1/reports/students/{student_id}`
  - Deve retornar contratado, saldo e total validado do aluno.

- `GET /api/v1/reports/instructors/{instructor_id}`
  - Deve retornar total de aulas, validadas e pendentes do instrutor.
