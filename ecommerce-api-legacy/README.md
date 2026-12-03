# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, refatorada para MVC pela skill `refactor-arch`.

## Como rodar

Requer Node.js 20.17 ou superior.

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória por padrão e carrega os seeds no boot.

## Configuração

As variáveis são lidas do ambiente. Para usar um arquivo, copie `.env.example` para `.env` e rode `node --env-file=.env src/app.js`.

| Variável | Padrão | Uso |
|---|---|---|
| `PORT` | `3000` | Porta HTTP |
| `NODE_ENV` | `development` | Em `production`, o boot exige `ADMIN_TOKEN` |
| `DB_PATH` | `:memory:` | Arquivo SQLite (use um arquivo novo; não há migração do esquema antigo) |
| `ADMIN_TOKEN` | vazio | Quando definido, protege o relatório e a exclusão de usuário |
| `SEED_USER_PASSWORD` | aleatória | Senha do usuário de seed |

**Sem `ADMIN_TOKEN`, as rotas administrativas ficam abertas** (um aviso é registrado no boot).

## Rotas

| Método | Rota | Observação |
|---|---|---|
| POST | `/api/checkout` | Campos obrigatórios: `usr`, `eml`, `pwd`, `c_id`, `card`. E-mail já cadastrado exige a senha da conta |
| GET | `/api/admin/financial-report` | Cabeçalho `X-Admin-Token` |
| DELETE | `/api/users/:id` | Cabeçalho `X-Admin-Token`; anonimiza o usuário e preserva o histórico financeiro |

Exemplos de requisições estão em `api.http`.

## Estrutura

```
src/
├── app.js          # composition root e listen
├── config/         # leitura do ambiente
├── database/       # conexão, esquema e seed
├── models/         # acesso a dados
├── services/       # checkout, pagamento e relatório
├── controllers/    # tradução HTTP
├── validators/     # validação de entrada
├── routes/         # mapa de rotas
├── middlewares/    # autenticação administrativa e erros
├── security/       # hash de senha
├── errors.js
└── logger.js
```
