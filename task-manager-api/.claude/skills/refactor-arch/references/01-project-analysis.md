# Análise de projeto — heurísticas (Fase 1)

## 1. Linguagem e gerenciador de dependências

| Sinal na raiz | Linguagem | Gerenciador |
|---|---|---|
| `package.json` (+ `tsconfig.json`) | JavaScript (TypeScript) | npm, yarn, pnpm (conferir o lockfile) |
| `requirements.txt`, `pyproject.toml`, `Pipfile` | Python | pip, poetry, pipenv |
| `pom.xml`, `build.gradle` | Java/Kotlin | maven, gradle |
| `go.mod` | Go | go modules |
| `Gemfile` | Ruby | bundler |
| `composer.json` | PHP | composer |
| `*.csproj`, `*.sln` | C# | dotnet |

Sem manifesto: decida pela extensão predominante e pelos imports.

## 2. Framework e versão

Confirme pelo **import no código** e pela versão no manifesto ou lockfile. Dependência declarada e nunca importada não define o framework (registre como dependência sem uso).

| Linguagem | Sinal no código | Framework |
|---|---|---|
| Python | `from flask import`, `Flask(__name__)`, `Blueprint` | Flask |
| Python | `django`, `urls.py`, `manage.py` | Django |
| Python | `FastAPI()`, `APIRouter` | FastAPI |
| JS/TS | `require('express')`, `express()`, `express.Router()` | Express |
| JS/TS | `@nestjs/*` | NestJS |
| JS/TS | `fastify()`, `new Koa()` | Fastify, Koa |
| Java | `@SpringBootApplication`, `@RestController` | Spring Boot |
| Ruby | `Rails.application`, `Sinatra::Base` | Rails, Sinatra |
| Go | `gin.Default()`, `echo.New()`, `http.HandleFunc` | Gin, Echo, net/http |
| PHP | `Illuminate\\`, `Route::get` | Laravel |

## 3. Banco de dados e tabelas

- **Driver/ORM:** `sqlite3`, `psycopg`, `pymysql`, `SQLAlchemy`, `pg`, `mysql2`, `mongoose`, `sequelize`, `prisma`, `typeorm`, JPA, ActiveRecord.
- **Conexão:** strings `sqlite:///`, `postgres://`, `:memory:`, variáveis `DATABASE_URL`.
- **Tabelas:** `CREATE TABLE`, classes de model (`__tablename__`, `@Entity`, `sequelize.define`), migrations, scripts de seed.
- Anote como o esquema nasce (boot, migration, seed manual) e se o banco é persistente ou em memória. Isso define como validar.

## 4. Domínio

Deduza das entidades (tabelas, models), dos caminhos das rotas e dos textos de resposta. Escreva uma linha: tipo de sistema + entidades principais + fluxo crítico, se houver (ex.: pagamento, pedido, matrícula). Não confie só no nome do projeto ou na descrição do manifesto.

## 5. Arquitetura atual

Classifique e justifique com arquivos:

| Classe | Sinais |
|---|---|
| Monólito sem camadas | Rotas, SQL e regra de negócio misturados; um arquivo ou classe faz tudo; entry point com lógica |
| Camadas nominais | Há arquivos `models`/`controllers`, mas cada um acumula vários domínios ou responsabilidades de outra camada |
| MVC parcial | Pastas por camada, porém rotas validam, calculam e serializam; models expõem dados sensíveis; services sem uso |
| MVC consistente | Dependências em um só sentido, controllers finos, configuração e erros centralizados |

Verifique também: onde nasce a aplicação (composition root), como a configuração é lida, onde erros são tratados, se há testes.

## 6. Inventário de rotas

Encontre todos os registros de rota, inclusive os feitos fora do padrão:

- Python: `@app.route`, `@bp.route`, `add_url_rule`, `@app.get`, `path(` / `re_path(`.
- JS/TS: `app.get|post|put|patch|delete|use`, `router.*`, rotas registradas dentro de métodos de classe.
- Java: `@GetMapping` e afins. Ruby/PHP: arquivos de rotas.

Para cada rota registre método, caminho, handler, `arquivo:linha`, entrada esperada (body, query, params) e se é destrutiva ou administrativa. Exemplos de requisição existentes (`*.http`, coleções, README) ajudam a montar a validação.

## 7. Contagem de arquivos

Conte arquivos de código-fonte e linhas totais. Excluir: `.claude/`, `node_modules/`, `.venv/`, `venv/`, `__pycache__/`, `dist/`, `build/`, lockfiles, bancos, logs. Arquivos vazios de pacote (`__init__.py` sem código) são contados à parte, com essa observação. Liste os arquivos para a contagem ser conferível.
