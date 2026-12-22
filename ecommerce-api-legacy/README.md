# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, usada como entrada do desafio `refactor-arch` e refatorada para MVC.

## Como rodar

Requer Node.js 20.17 ou mais novo.

```bash
npm install
ADMIN_TOKEN=troque-este-valor npm start
```

A aplicação sobe em `http://localhost:3000` (mude com `PORT`). O banco SQLite é em memória e carrega o seed no boot.

As variáveis estão em `.env.example`. A aplicação não lê `.env` sozinha; com Node 20.6 ou mais novo use `node --env-file=.env src/app.js`.

| Variável | Uso |
|---|---|
| `PORT` | Porta HTTP (padrão 3000) |
| `ADMIN_TOKEN` | Credencial das rotas administrativas. Sem ela, essas rotas respondem 401 |
| `SEED_USER_PASSWORD` | Senha da conta de seed. Sem ela, a senha é aleatória |

## Rotas

| Método | Rota | Acesso |
|---|---|---|
| POST | `/api/checkout` | pública; e-mail já cadastrado exige a senha da conta |
| GET | `/api/admin/financial-report` | admin (`X-Admin-Token`) |
| DELETE | `/api/users/:id` | admin (`X-Admin-Token`); apaga também matrículas e pagamentos |

Exemplos de requisições estão em `api.http`.

## Estrutura

```
src/
├── app.js          # composition root
├── config/         # leitura do ambiente
├── database/       # conexão, esquema e seed
├── models/         # acesso a dados
├── services/       # checkout, pagamento, relatório, usuário, senha
├── controllers/    # HTTP → service
├── routes/         # mapa de rotas
├── middlewares/    # autenticação de admin e erros
└── validators/     # validação de entrada
```
