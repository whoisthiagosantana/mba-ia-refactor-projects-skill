# Playbook de refatoração (Fase 3)

Cada transformação indica os anti-patterns que resolve. Os exemplos usam um domínio neutro (biblioteca): reproduza o padrão com os nomes, a stack e as convenções do projeto.

## T-01 — Consultas parametrizadas (AP-01)

Antes:
```python
cursor.execute("SELECT * FROM books WHERE title LIKE '%" + term + "%' AND year = " + str(year))
```
Depois:
```python
cursor.execute(
    "SELECT * FROM books WHERE title LIKE ? AND year = ?",
    (f"%{term}%", year),
)
```
Filtros opcionais: acumule cláusulas fixas e uma lista de parâmetros. Identificadores (coluna, ordenação) vêm de lista permitida.

## T-02 — Configuração fora do código (AP-02, AP-16)

Antes:
```javascript
const config = { dbPass: "hunter2", apiKey: "sk_live_abc", port: 3000 };
```
Depois:
```javascript
// src/config/index.js
const config = {
  port: Number(process.env.PORT) || 3000,
  dbPass: process.env.DB_PASS || null,
  apiKey: process.env.PAYMENT_API_KEY || null,
};
module.exports = Object.freeze(config);
```
Python:
```python
# config/settings.py
import os, secrets

class Settings:
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    PORT = int(os.getenv("PORT", "5000"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
```
Apague configuração que ninguém lê. Se a dependência de `.env` não existe, não a adicione sem necessidade.

## T-03 — Quebrar god file por domínio e camada (AP-03)

Antes:
```javascript
class LibraryManager {
  constructor() { this.db = new Database(); }
  initDb() { /* tabelas e seed */ }
  setupRoutes(app) { app.post('/loans', (req, res) => { /* validação, SQL, regra, resposta */ }); }
}
```
Depois:
```javascript
// src/models/loanModel.js
const loanModel = (db) => ({
  create: (bookId, userId) => db.run('INSERT INTO loans (book_id, user_id) VALUES (?, ?)', [bookId, userId]),
});
// src/controllers/loanController.js
const loanController = (loanService) => ({
  create: async (req, res) => res.status(201).json(await loanService.lend(req.body)),
});
// src/routes/loanRoutes.js
module.exports = (router, controller) => router.post('/loans', asyncHandler(controller.create));
```
Ordem segura: mova primeiro os dados (models), depois regras (services), depois handlers (controllers e rotas).

## T-04 — Neutralizar superfície perigosa (AP-04)

Antes:
```python
@app.route("/admin/exec", methods=["POST"])
def run_sql():
    cursor.execute(request.get_json()["sql"])
```
Depois:
```python
# middlewares/admin_guard.py
def dangerous_operation(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        token = current_app.config.get("ADMIN_TOKEN")
        enabled = current_app.config.get("ENABLE_DANGEROUS_ADMIN")
        sent = request.headers.get("X-Admin-Token", "")
        if not (enabled and token and hmac.compare_digest(sent.encode(), token.encode())):
            return jsonify({"erro": "Operação administrativa desabilitada", "sucesso": False}), 403
        return view(*args, **kwargs)
    return wrapper
```
A rota permanece no inventário; muda quem pode usá-la.

## T-05 — Hash de senha adequado (AP-05)

Antes:
```python
user.password = hashlib.md5(raw.encode()).hexdigest()
```
Depois:
```python
from werkzeug.security import generate_password_hash, check_password_hash
user.password = generate_password_hash(raw)
ok = check_password_hash(user.password, raw)
```
Node, sem dependência nova:
```javascript
const { scryptSync, randomBytes, timingSafeEqual } = require('node:crypto');
const hash = (pwd) => { const salt = randomBytes(16); return `${salt.toString('hex')}:${scryptSync(pwd, salt, 64).toString('hex')}`; };
const verify = (pwd, stored) => { const [s, h] = stored.split(':'); return timingSafeEqual(Buffer.from(h, 'hex'), scryptSync(pwd, Buffer.from(s, 'hex'), 64)); };
```
Atualize o seed para gravar hash. Se há banco existente com hash antigo, verifique no formato antigo e regrave no novo durante o login. Senha ausente é erro 400 (ou valor aleatório, se o contrato permite criar sem senha), nunca um padrão fixo.

## T-06 — Serialização e logs sem dado sensível (AP-06)

Antes:
```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}
```
Depois:
```python
PUBLIC_FIELDS = ("id", "email")

def to_dict(self):
    return {field: getattr(self, field) for field in PUBLIC_FIELDS}
```
Logs: mascare (`**** 1234`) ou omita cartão, senha, chave. Health devolve status, não configuração.

## T-07 — Extrair regra de negócio para service (AP-07)

Antes:
```python
def return_book():
    data = request.get_json()
    days = (today - loan.due).days
    fee = days * 2.5 if days > 7 else 0
    db.session.commit()
    print("enviando e-mail")
    return jsonify(fee=fee)
```
Depois:
```python
# services/loan_service.py
class LoanService:
    def __init__(self, loans, notifier):
        self.loans, self.notifier = loans, notifier

    def give_back(self, loan_id, today):
        loan = self.loans.get_or_fail(loan_id)
        fee = late_fee(loan.due, today)
        self.loans.close(loan, fee)
        self.notifier.returned(loan)
        return fee

# controllers/loan_controller.py
def return_book(loan_id):
    return jsonify(fee=loan_service.give_back(loan_id, date.today())), 200
```

## T-08 — Injeção de dependência no lugar de estado global (AP-08)

Antes:
```python
connection = None
def get_db():
    global connection
    if connection is None:
        connection = sqlite3.connect("lib.db", check_same_thread=False)
    return connection
```
Depois:
```python
# database.py
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
```
Registre `app.teardown_appcontext(close_db)` e crie esquema/seed uma vez na factory. Em Node, crie a conexão no composition root e passe-a por parâmetro; banco `:memory:` exige uma conexão única, injetada. Cache global sem leitor é removido.

## T-09 — Token verificável e papel controlado pelo servidor (AP-09)

Antes:
```python
return jsonify(token="token-" + str(user.id))
```
Depois:
```python
from itsdangerous import URLSafeTimedSerializer
signer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="auth")
return jsonify(token=signer.dumps({"uid": user.id}))
```
(Use a biblioteca de assinatura que a stack já traz; em Node, HMAC com `node:crypto` e expiração.) Papel elevado vindo do corpo só é aceito de quem apresentar o token de administrador, quando configurado.

## T-10 — Transação e integridade (AP-10)

Antes:
```javascript
db.run('INSERT INTO loans ...');
db.run('UPDATE books SET copies = copies - 1 ...');
```
Depois:
```javascript
await db.run('BEGIN IMMEDIATE');
try {
  const { changes } = await db.run('UPDATE books SET copies = copies - 1 WHERE id = ? AND copies > 0', [bookId]);
  if (changes !== 1) throw new DomainError(400, 'Sem exemplares');
  await db.run('INSERT INTO loans (book_id, user_id) VALUES (?, ?)', [bookId, userId]);
  await db.run('COMMIT');
} catch (error) {
  await db.run('ROLLBACK');
  throw error;
}
```
Com uma única conexão compartilhada, serialize as transações (fila de promises) para requisições simultâneas não se intercalarem. Python/sqlite3: `with db:` envolve a transação. ORM: um `commit` por caso de uso, `rollback` no handler de erro. Exclusão: remova ou desvincule os filhos na mesma transação.

## T-11 — Eliminar N+1 (AP-11)

Antes:
```python
for loan in Loan.query.all():
    name = User.query.get(loan.user_id).name
```
Depois:
```python
from sqlalchemy.orm import joinedload
loans = db.session.scalars(db.select(Loan).options(joinedload(Loan.user))).all()
```
Contagens:
```python
rows = db.session.execute(db.select(Loan.status, db.func.count()).group_by(Loan.status)).all()
```
SQL puro: um `JOIN` e agrupamento em memória pela chave do pai. Preserve a ordem e os itens sem filhos (`LEFT JOIN`).

## T-12 — Unificar duplicação (AP-12)

Antes:
```python
if loan.due and loan.due < now and loan.status != "returned":
    data["late"] = True   # repetido em várias rotas
```
Depois:
```python
class Loan(db.Model):
    def is_late(self, now):
        return bool(self.due and self.due < now and self.status != "returned")

    def to_dict(self, now):
        return {**self.base_fields(), "late": self.is_late(now)}
```
Antes de unificar, confira se as cópias devolvem os mesmos campos; diferenças de contrato viram parâmetros do serializador.

## T-13 — Validação na borda (AP-13)

Antes:
```python
data = request.get_json()
if data["copies"] < 0: ...
```
Depois:
```python
def validate_book(data, partial=False):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    copies = data.get("copies")
    if copies is None and partial:
        return data
    if isinstance(copies, bool) or not isinstance(copies, int) or copies < 0:
        raise ValidationError("Quantidade inválida")
    return data
```
Use o mesmo validador no create e no update. Preserve as mensagens originais. Use `request.get_json(silent=True)` para corpo ausente virar 400.

## T-14 — Tratamento central de erros (AP-14, AP-16)

Antes:
```python
def get_book(id):
    try:
        ...
    except Exception as e:
        return jsonify({"error": str(e)}), 500
```
Depois:
```python
class DomainError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message, self.status = message, status

def register_error_handlers(app):
    @app.errorhandler(DomainError)
    def domain(error):
        return jsonify({"error": error.message}), error.status

    @app.errorhandler(Exception)
    def unexpected(error):
        if isinstance(error, HTTPException):
            return error
        app.logger.exception("Erro não tratado")
        return jsonify({"error": "Erro interno"}), 500
```
Express:
```javascript
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
app.use((err, req, res, next) => {
  const status = err.status || 500;
  if (status >= 500) console.error(err);
  res.status(status).send(status >= 500 ? 'Erro interno' : err.message);
});
```
Mantenha o formato de erro original (JSON ou texto, mesmas chaves).

## T-15 — Substituir API obsoleta (AP-15)

Antes:
```python
now = datetime.utcnow()
book = Book.query.get(book_id)
```
Depois:
```python
def utc_now():
    # naive em UTC: compatível com colunas DateTime sem timezone
    return datetime.now(timezone.utc).replace(tzinfo=None)

now = utc_now()
book = db.session.get(Book, book_id)
```
Node: `new Buffer(x)` → `Buffer.from(x)`; callbacks aninhados → promessas:
```javascript
const get = (db, sql, params) => new Promise((ok, fail) => db.get(sql, params, (e, row) => (e ? fail(e) : ok(row))));
```
Para `run`, resolva com `this.lastID` e `this.changes` (use `function`, não arrow).

## T-16 — Legibilidade: constantes, nomes, logging, limpeza (AP-17 a AP-20)

Antes:
```javascript
let u = req.body.usr;
if (d > 7) f = d * 2.5;
console.log(u);
```
Depois:
```javascript
const GRACE_DAYS = 7;
const DAILY_FEE = 2.5;
const { usr: userName } = req.body;           // o nome do campo público não muda
const fee = daysLate > GRACE_DAYS ? daysLate * DAILY_FEE : 0;
logger.info('Devolução registrada', { loanId });
```
Python: `logging.getLogger(__name__)` no lugar de `print`. Remova imports, funções e dependências sem uso depois de confirmar por busca; um service sem chamador é ligado ao fluxo apenas se isso não mudar o comportamento, senão é removido.
