# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`, refatorada para MVC.

## Como rodar

```bash
pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export SEED_ADMIN_PASSWORD='escolha-uma-senha' SEED_USER_PASSWORD='escolha-outra'
python app.py
```

A aplicação sobe em `http://localhost:5000` (`PORT` troca a porta). O banco SQLite (`loja.db`) é criado no primeiro boot com produtos e usuários de exemplo.

Sem as variáveis a aplicação também sobe, mas as senhas das contas de exemplo são aleatórias (ninguém consegue usá-las) e os tokens expiram a cada reinício. Para definir senhas depois, apague o `loja.db` e suba de novo com as variáveis. Todas as variáveis estão em `.env.example`.

## Autenticação

```bash
curl -X POST localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email": "admin@loja.com", "senha": "escolha-uma-senha"}'
curl localhost:5000/pedidos -H "Authorization: Bearer <token>"
```

| Acesso | Rotas |
|---|---|
| Público | `GET /`, `GET /health`, `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>`, `POST /usuarios`, `POST /login` |
| Autenticado | `POST /pedidos` (para si; admin, para qualquer usuário) |
| Dono ou admin | `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` |
| Admin | `POST`, `PUT`, `DELETE` de produtos, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`, `POST /admin/reset-db` |
| Removida (410) | `POST /admin/query` |

## Estrutura

```
app.py          composition root
config/         leitura do ambiente
routes/         método e caminho → controller, com a classe de acesso
controllers/    validação e montagem da resposta
services/       pedido, relatório e notificação
models/         SQL parametrizado e serialização
middlewares/    autenticação e tratamento de erros
database.py     conexão por requisição, transação, esquema e seed
```
