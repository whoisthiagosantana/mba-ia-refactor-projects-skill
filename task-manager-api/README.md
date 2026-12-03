# task-manager-api

API de Task Manager em Python/Flask (usuários, tasks, categorias e relatórios), organizada em MVC.

## Como rodar

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` **apaga** os dados do banco SQLite (`instance/tasks.db`) e grava usuários, categorias e tasks de exemplo. Sem `SEED_PASSWORD`, ele gera uma senha aleatória por usuário e a mostra no terminal; para escolher uma:

```bash
SEED_PASSWORD='uma-senha' python seed.py
```

## Configuração

Tudo é opcional em desenvolvimento. O arquivo `.env` não é carregado automaticamente: exporte-o com `set -a; . ./.env; set +a` (modelo em `.env.example`).

| Variável | Padrão | Efeito |
|---|---|---|
| `APP_ENV` | `development` | `production` torna `SECRET_KEY` obrigatória |
| `SECRET_KEY` | aleatória a cada boot | Assina o token devolvido no login |
| `ADMIN_TOKEN` | vazio | Quando definido, protege as operações administrativas |
| `DATABASE_URL` | `sqlite:///tasks.db` | Banco de dados |
| `HOST` / `PORT` | `0.0.0.0` / `5000` | Endereço de escuta |
| `DEBUG` | `false` | Depurador do Flask; não ative em rede exposta |
| `CORS_ORIGINS` | `*` | Origens permitidas, separadas por vírgula |
| `MAX_CONTENT_LENGTH` | `1048576` | Tamanho máximo do corpo, em bytes |
| `SEED_PASSWORD` | vazio | Senha dos usuários criados pelo seed |

Com `ADMIN_TOKEN` definido, exigem o cabeçalho `X-Admin-Token`: `DELETE /users/<id>`, `DELETE /categories/<id>`, criar usuário com `role` diferente de `user` e alterar `role` ou `active`.

**Limitação:** as demais rotas continuam sem autenticação, como na API original. Não exponha a aplicação a redes não confiáveis.

Bancos criados pela versão anterior continuam funcionando: o hash MD5 de cada conta é substituído no primeiro login bem-sucedido.

## Estrutura

```
app.py          composition root (create_app)
config/         leitura de variáveis de ambiente
routes/         método e caminho -> controller
controllers/    entrada e resposta HTTP
services/       regras, validação e relatórios
models/         entidades, consultas e serialização
middlewares/    erros e proteção administrativa
utils/          relógio UTC
```
