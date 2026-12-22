# task-manager-api

API de Task Manager em Python/Flask, organizada em MVC.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000` (variável `PORT`). O `seed.py` **apaga** o banco SQLite (`instance/tasks.db`) e o popula com usuários, categorias e tasks de exemplo.

As senhas do seed vêm de `SEED_ADMIN_PASSWORD` (admin) e `SEED_USER_PASSWORD` (demais). Sem elas, o seed gera senhas aleatórias e as mostra uma única vez.

Bancos criados pela versão anterior guardam senhas em MD5, que não são mais aceitas: rode o seed de novo ou redefina as senhas com `PUT /users/<id>` usando `X-Admin-Token`.

## Autenticação

`POST /login` devolve `token`. Envie `Authorization: Bearer <token>`. O `X-Admin-Token` (variável `ADMIN_TOKEN`) é a credencial administrativa de máquina.

| Acesso | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `POST /login`, `POST /users`, `GET /categories` |
| Autenticado (só os próprios registros) | `GET/POST /tasks`, `GET /tasks/search`, `GET /tasks/stats` |
| Dono ou admin | `/tasks/<id>`, `/users/<id>`, `GET /users/<id>/tasks`, `GET /reports/user/<id>` |
| Admin | `GET /users`, `GET /reports/summary`, `POST/PUT/DELETE /categories` |

## Configuração

Veja `.env.example`. Com `APP_ENV=production`, `SECRET_KEY` é obrigatória.

## Estrutura

`routes/` → `controllers/` → `services/` → `models/`, com `middlewares/` (autenticação e erros) e `config/`.
