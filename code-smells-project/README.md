# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

Os usuários de exemplo (`admin@loja.com`, `joao@email.com`, `maria@email.com`) só têm senha utilizável se ela for informada antes da criação do banco:

```bash
SEED_ADMIN_PASSWORD='escolha-uma' SEED_CLIENT_PASSWORD='escolha-outra' python app.py
```

Bancos criados pela versão anterior continuam funcionando: no boot, as senhas em texto puro são convertidas para hash.

## Configuração

Todas as variáveis são opcionais em desenvolvimento. Veja `.env.example` (a aplicação não carrega arquivos `.env`; exporte as variáveis no shell).

| Variável | Padrão | Uso |
|---|---|---|
| `APP_ENV` | `development` | em `production`, `SECRET_KEY` é obrigatória |
| `SECRET_KEY` | aleatória a cada boot | assinatura dos tokens |
| `DEBUG` | `false` | depurador do Flask |
| `HOST` | `0.0.0.0` (`127.0.0.1` com debug) | interface de escuta |
| `PORT` | `5000` | porta |
| `DB_PATH` | `loja.db` | arquivo SQLite |
| `CORS_ORIGINS` | `*` | origens separadas por vírgula |
| `MAX_CONTENT_LENGTH` | `1048576` | tamanho máximo do corpo, em bytes |
| `TOKEN_MAX_AGE` | `3600` | validade do token, em segundos |
| `SEED_ADMIN_PASSWORD`, `SEED_CLIENT_PASSWORD` | aleatórias | senhas dos usuários de exemplo |
| `ADMIN_TOKEN` | vazio | protege as rotas administrativas |
| `ENABLE_DANGEROUS_ADMIN` | `false` | habilita `/admin/reset-db` e `/admin/query` |

## Autenticação

`POST /login` devolve `dados.token`.

Com `ADMIN_TOKEN` definido, passam a exigir o cabeçalho `X-Admin-Token: <ADMIN_TOKEN>` ou `Authorization: Bearer <token de um usuário admin>`:

- `POST /produtos`, `PUT /produtos/<id>`, `DELETE /produtos/<id>`
- `GET /usuarios`
- `GET /pedidos`, `PUT /pedidos/<id>/status`
- `GET /relatorios/vendas`

`POST /admin/reset-db` e `POST /admin/query` respondem `403`, a menos que `ENABLE_DANGEROUS_ADMIN=true`, `ADMIN_TOKEN` esteja definido e o cabeçalho `X-Admin-Token` seja enviado.

## Estrutura

```
app.py          composition root
config/         leitura do ambiente
database.py     conexão por requisição, transações, esquema e seed
errors.py       erros de domínio
routes/         método e caminho -> controller
controllers/    validação da entrada e resposta
services/       pedidos, autenticação, relatório, notificações
models/         acesso a dados e serialização
middlewares/    erros e autorização
```
