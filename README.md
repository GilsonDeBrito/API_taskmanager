# TaskManager | API de Gestão de Utilizadores e Tarefas

API REST para gerir tarefas pessoais e de equipa. Cada utilizador tem as suas
tarefas e pode atribuí-las a outros utilizadores.

**Tecnologias:** Python, Django, Django REST Framework, PostgreSQL

## Como correr

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
python manage.py test           # correr os testes
```

Configure `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`
e `POSTGRES_PORT` no ambiente antes de correr os comandos. Os valores padrão
são `taskmanager`, `postgres`, senha vazia, `localhost` e `5432`. Crie a base
de dados PostgreSQL indicada antes de executar as migrations.

## Estrutura

```
config/             configurações
tarefas/
  models.py         Categoria e Tarefa (relações com User)
  serializers.py    validação dos dados
  views.py          endpoints
  permissions.py    quem pode editar/apagar/mudar estado
  services.py       regras de negócio (transições de estado, resumo)
  tests.py
```

## Regras principais

- Cada utilizador vê as tarefas que criou e as que lhe foram atribuídas (admin vê todas).
- Só o dono (ou admin) edita e apaga; o responsável só pode mudar o estado.
- O estado segue um fluxo: `PENDENTE → EM_PROGRESSO → CONCLUIDA` (e pode reabrir).
- Categorias são privadas de cada utilizador.

## Endpoints

Autenticação: `Authorization: Token <token>`

| Método | URL | Descrição |
|--------|-----|-----------|
| POST | `/api/auth/registo/` | Criar conta |
| POST | `/api/auth/login/` | Obter token |
| GET | `/api/utilizadores/me/` | Dados do utilizador atual |
| GET | `/api/utilizadores/` | Listar utilizadores (admin) |
| CRUD | `/api/tarefas/` | Tarefas (`?estado=`, `?prioridade=`, `?search=`, `?ordering=`) |
| POST | `/api/tarefas/{id}/estado/` | Mudar estado: `{"estado": "EM_PROGRESSO"}` |
| GET | `/api/tarefas/resumo/` | Totais por estado e atrasadas |
| CRUD | `/api/categorias/` | Categorias do utilizador |
