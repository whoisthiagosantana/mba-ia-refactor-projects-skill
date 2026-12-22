================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1158 lines of code

## Summary
CRITICAL: 4 | HIGH: 2 | MEDIUM: 6 | LOW: 4

## Findings

### [CRITICAL] Segredos e credenciais no código
ID: F-01 (AP-02)
File: app.py:13; services/notification_service.py:7-10; seed.py:19, 26, 33
Description: `SECRET_KEY = 'super-s…'` fixo; usuário e senha SMTP (`email_password = 'sen…'`) no service; o seed cria contas, inclusive admin, com senhas literais de 4 caracteres.
Impact: Quem lê o repositório obtém a chave da aplicação, a conta de e-mail e o login de administrador de um banco populado pelo seed.
Recommendation: Ler segredos e senhas do seed de variáveis de ambiente, sem padrão fixo; documentar em `.env.example` (T-02).

### [CRITICAL] Senha armazenada com MD5 sem salt
ID: F-02 (AP-05)
File: models/user.py:27-32; routes/user_routes.py:64, 115
Description: `set_password` grava `hashlib.md5(pwd).hexdigest()` e `check_password` compara o mesmo hash; o mínimo aceito é de 4 caracteres.
Impact: Um vazamento da base, ou da própria API (F-03), permite recuperar as senhas por tabela pronta.
Recommendation: Usar `werkzeug.security` (hash com salt), já disponível com o Flask; exigir nova senha ou re-seed para contas antigas (T-05).

### [CRITICAL] Hash de senha devolvido nas respostas
ID: F-03 (AP-06)
File: models/user.py:16-25; routes/user_routes.py:33, 85-86, 129, 209
Description: `User.to_dict()` inclui `'password': self.password`, usado em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.
Impact: Qualquer pessoa, sem autenticação, obtém o hash MD5 de qualquer usuário. Severidade elevada de HIGH para CRITICAL porque a resposta entrega o segredo a qualquer chamador.
Recommendation: Remover `password` da serialização (T-06).

### [CRITICAL] Depurador exposto na rede
ID: F-04 (AP-16)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: O depurador do Werkzeug fica acessível pela rede e permite execução remota de código.
Recommendation: Debug desligado por padrão e controlado por variável de ambiente; porta sobrescrevível por `PORT` (T-02, T-14).

### [HIGH] Autenticação falsa e autorização ausente
ID: F-05 (AP-09)
File: routes/user_routes.py:10-25, 27-40, 42-90, 92-132, 134-151, 153-183, 185-211; routes/task_routes.py:11-299; routes/report_routes.py:12-223
Description: O login devolve `'fake-jwt-token-' + str(user.id)` e nenhuma rota o verifica. `role` é aceito do corpo no cadastro e na atualização (user_routes.py:52, 71-78, 119-122).
Impact: Qualquer um cria um admin, troca a senha ou o papel de outro usuário, apaga usuários com todas as suas tasks e lê relatórios e e-mails.
Recommendation: Token assinado e com expiração, verificado em middleware; matriz de acesso por rota (autenticada, dono ou admin, admin); ignorar `role` no cadastro público (T-09).

### [HIGH] Regra de negócio dentro das rotas
ID: F-06 (AP-07)
File: routes/report_routes.py:12-101, 103-155; routes/task_routes.py:85-154, 156-223, 273-299; routes/user_routes.py:42-90, 92-132, 153-183
Description: Os handlers misturam `request`/`jsonify` com validação, cálculo de atraso, produtividade, taxa de conclusão, unicidade de e-mail e exclusão em cascata. Não há controllers, e `services/` não é usado.
Impact: As regras não podem ser testadas nem reutilizadas sem HTTP, e já divergiram entre si (F-08).
Recommendation: Criar services para as regras e controllers finos; rotas apenas registram os caminhos (T-07).

### [MEDIUM] Consultas N+1 e agregação na aplicação
ID: F-07 (AP-11)
File: routes/task_routes.py:14-57, 275-287; routes/user_routes.py:12-22; routes/report_routes.py:19-33, 53-68, 159-163
Description: `User.query.get` e `Category.query.get` dentro do laço de tasks; `len(u.tasks)` por usuário; uma consulta de tasks por usuário e por categoria; várias contagens em sequência; a tabela inteira é carregada para contar atrasadas.
Impact: A latência de `/tasks`, `/users`, `/categories` e `/reports/summary` cresce com o volume de dados.
Recommendation: `GROUP BY` para as contagens, `joinedload` para as relações e filtro de atrasadas no banco (T-11).

### [MEDIUM] Código duplicado
ID: F-08 (AP-12)
File: routes/task_routes.py:17-39, 71-80, 110, 177, 283-287; routes/user_routes.py:15-23, 61, 106, 162-180; routes/report_routes.py:33-36, 132-135; models/task.py:38-60; utils/helpers.py:19-23, 57-116
Description: O cálculo de "atrasada" se repete em cinco handlers, apesar de `Task.is_overdue()` existir; a serialização de task é refeita à mão; as listas de status e o regex de e-mail se repetem.
Impact: Uma mudança de regra precisa ser feita em vários lugares.
Recommendation: Regra única no model, serializadores únicos e constantes centralizadas (T-12).

### [MEDIUM] Validação de entrada incompleta
ID: F-09 (AP-13)
File: routes/task_routes.py:96-114, 141-144, 166-182, 209-213, 261, 264; routes/user_routes.py:61, 102-103, 124-125; routes/report_routes.py:173-180, 196-202
Description: `priority` e `title` são comparados sem checar tipo; `int()` é aplicado direto na query string; `PUT /categories` usa `data` sem checar se existe; `name`, `active` e `color` são gravados sem validação.
Impact: Entradas como `priority="alta"` ou `?priority=x` geram erro 500, e valores inválidos são persistidos.
Recommendation: Validadores por recurso, com as mesmas regras em create e update, respondendo 400 (T-13).

### [MEDIUM] Tratamento de erros disperso e engolido
ID: F-10 (AP-14)
File: routes/task_routes.py:62-63, 137-138, 146-154, 204-205, 217-223, 231-238; routes/user_routes.py:80-90, 127-132, 144-151; routes/report_routes.py:182-188, 204-209, 217-223; utils/helpers.py:46-50, 88-89
Description: `try/except` repetido por handler, vários `except:` sem tipo e nenhum handler central.
Impact: A causa dos erros 500 se perde e o formato de erro fica inconsistente fora desses blocos.
Recommendation: Exceções de domínio e handler de erros central com log e rollback (T-14).

### [MEDIUM] APIs deprecated
ID: F-11 (AP-15)
File: ver a seção "Deprecated APIs"
Description: Uso de `datetime.utcnow()` e de `Model.query.get()`.
Impact: Avisos de depreciação hoje e quebra em versões futuras de Python e SQLAlchemy.
Recommendation: Substituir pelos equivalentes modernos, mantendo o formato de data das respostas (T-15).

### [MEDIUM] CORS aberto e configuração fixa
ID: F-12 (AP-16)
File: app.py:11, 15
Description: `CORS(app)` libera qualquer origem, a URI do banco é literal e não há limite de tamanho de corpo.
Impact: Qualquer site pode chamar a API pelo navegador, e mudar de ambiente exige editar o código.
Recommendation: Configuração por ambiente, origens de CORS configuráveis e `MAX_CONTENT_LENGTH` (T-02, T-14).

### [LOW] Magic numbers e strings
ID: F-13 (AP-17)
File: routes/task_routes.py:96, 99, 104, 110, 113; routes/user_routes.py:64, 71; routes/report_routes.py:24-28, 45, 129, 180
Description: Limites de título, prioridade, papéis, janela de 7 dias e cor padrão aparecem como literais, enquanto as constantes de `utils/helpers.py:110-116` não são usadas.
Impact: A regra fica implícita e fácil de alterar pela metade.
Recommendation: Usar constantes nomeadas em um único módulo (T-16).

### [LOW] Nomes pouco descritivos
ID: F-14 (AP-18)
File: routes/task_routes.py:16, 268; routes/user_routes.py:14, 37; routes/report_routes.py:24-28, 55, 161; models/category.py:14
Description: `t`, `u`, `c`, `d` e `p1`…`p5` representam entidades e contagens.
Impact: A leitura dos relatórios e das serializações fica mais difícil.
Recommendation: Renomear variáveis internas, sem mudar os campos da API (T-16).

### [LOW] print como log
ID: F-15 (AP-19)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39-41
Description: Eventos e erros são escritos com `print`.
Impact: Não há nível, origem nem stack trace.
Recommendation: Usar `logging` (T-16).

### [LOW] Código morto e dependências sem uso
ID: F-16 (AP-20)
File: services/notification_service.py:1-48; utils/helpers.py:1-116; models/task.py:38-60; models/user.py:34-38; requirements.txt:4-6; app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8
Description: `NotificationService` nunca é instanciado; as funções de `helpers.py` não são chamadas (`format_date` e `calculate_percentage` são só importadas); há imports sem uso; `marshmallow`, `requests` e `python-dotenv` não são importados.
Impact: Sugere funcionalidades que não existem e amplia a superfície de dependências.
Recommendation: Remover o que não tem uso ou passar a usar o que for aproveitado na refatoração (T-16).

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| `datetime.utcnow()` (chamada ou default) | models/category.py:11; models/task.py:15, 16, 52; models/user.py:14; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66, 67, 69, 70, 74 | `datetime.now(timezone.utc)` (cuidar da comparação naive x aware) | F-11 |
| `Model.query.get(id)` | routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213 | `db.session.get(Model, id)` | F-11 |
| `Model.query...` (estilo legado) | routes/task_routes.py:14, 247, 275-281; routes/user_routes.py:12, 35, 67, 109, 140, 159, 197; routes/report_routes.py:15-30, 46-56, 109, 159, 163; seed.py:11-13, 94-96 | `db.session.execute(db.select(Model)...)` | F-11 |

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
| GET | /health | app.py:22 |
| GET | / | app.py:26 |
| GET | /tasks | routes/task_routes.py:11 |
| GET | /tasks/<int:task_id> | routes/task_routes.py:65 |
| POST | /tasks | routes/task_routes.py:85 |
| PUT | /tasks/<int:task_id> | routes/task_routes.py:156 |
| DELETE | /tasks/<int:task_id> | routes/task_routes.py:225 |
| GET | /tasks/search | routes/task_routes.py:240 |
| GET | /tasks/stats | routes/task_routes.py:273 |
| GET | /users | routes/user_routes.py:10 |
| GET | /users/<int:user_id> | routes/user_routes.py:27 |
| POST | /users | routes/user_routes.py:42 |
| PUT | /users/<int:user_id> | routes/user_routes.py:92 |
| DELETE | /users/<int:user_id> | routes/user_routes.py:134 |
| GET | /users/<int:user_id>/tasks | routes/user_routes.py:153 |
| POST | /login | routes/user_routes.py:185 |
| GET | /reports/summary | routes/report_routes.py:12 |
| GET | /reports/user/<int:user_id> | routes/report_routes.py:103 |
| GET | /categories | routes/report_routes.py:157 |
| POST | /categories | routes/report_routes.py:167 |
| PUT | /categories/<int:cat_id> | routes/report_routes.py:190 |
| DELETE | /categories/<int:cat_id> | routes/report_routes.py:211 |

================================
Total: 16 findings
================================
