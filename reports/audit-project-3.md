================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   12 analyzed | ~1158 lines of code

## Summary
CRITICAL: 4 | HIGH: 2 | MEDIUM: 7 | LOW: 4

## Findings

### [CRITICAL] Segredos e credenciais no código
ID: F-01 (AP-02)
File: app.py:13; services/notification_service.py:7-10; seed.py:19, 26, 33
Description: `SECRET_KEY` fixa (`super…`); host, usuário e senha de SMTP (`email_password`, `senh…`) no construtor de `NotificationService`; o seed cria contas, inclusive uma `admin`, com senhas de 4 caracteres escritas no código.
Impact: Quem lê o repositório obtém a chave da aplicação, a credencial de e-mail e o login de administrador de qualquer base populada pelo seed. Trocar qualquer um exige alterar código.
Recommendation: Ler segredos de variáveis de ambiente por um módulo de configuração, com `.env.example`; senhas de seed configuráveis ou geradas (T-02).

### [CRITICAL] Senha armazenada com MD5 sem salt
ID: F-02 (AP-05)
File: models/user.py:27-32
Description: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()` e `check_password` compara o mesmo MD5.
Impact: Um vazamento da tabela `users` permite recuperar as senhas por tabela pronta ou força bruta. Senhas iguais geram hashes iguais.
Recommendation: Usar `werkzeug.security.generate_password_hash`/`check_password_hash`, já disponível com o Flask, e tratar os hashes antigos (T-05).

### [CRITICAL] Hash de senha devolvido nas respostas
ID: F-03 (AP-06)
File: models/user.py:16-25 (campo na linha 21); routes/user_routes.py:33, 85-86, 129, 209
Description: `User.to_dict()` inclui `password`, e é usado em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`. Severidade elevada de HIGH para CRITICAL porque qualquer chamador, sem autenticação, recebe o hash.
Impact: Iterando ids em `GET /users/<id>` se obtêm e-mail, papel e hash MD5 de todas as contas.
Recommendation: Remover `password` da serialização pública (T-06).

### [CRITICAL] Depurador ativo exposto na rede
ID: F-04 (AP-16)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`. Severidade elevada de MEDIUM para CRITICAL, conforme o catálogo, pela combinação de debug fixo e escuta em todas as interfaces.
Impact: O depurador interativo do Werkzeug fica acessível pela rede e pode permitir execução remota de código; tracebacks expõem código e caminhos.
Recommendation: Debug desligado por padrão e controlado por variável de ambiente; host e porta configuráveis (T-02, T-14).

### [HIGH] Autenticação falsa e ausência de autorização
ID: F-05 (AP-09)
File: routes/user_routes.py:52, 71-78, 119-125, 134-151, 207-211; routes/task_routes.py:85, 156, 225; routes/report_routes.py:167, 190, 211
Description: O login devolve `'fake-jwt-token-' + str(user.id)` e nenhuma rota verifica token. `role` é aceito do corpo em `POST /users` e `PUT /users/<id>`, e `active` em `PUT /users/<id>`. Escritas e exclusões são anônimas.
Impact: Qualquer pessoa cria um `admin`, troca a senha de outra conta ou apaga usuários com todas as suas tasks.
Recommendation: Emitir token assinado com expiração, exigir autenticação nas rotas sensíveis e permitir `role`/`active` somente a administrador (T-09). Isso muda o contrato dos clientes e deve constar como mudança intencional.

### [HIGH] Regra de negócio e relatórios dentro das rotas
ID: F-06 (AP-07)
File: routes/task_routes.py:11-63, 85-154, 156-223, 273-299; routes/user_routes.py:134-151, 185-211; routes/report_routes.py:12-101, 103-155, 157-223
Description: Os handlers calculam atraso, estatísticas, produtividade e taxa de conclusão, validam, aplicam a exclusão em cascata e serializam. Não há camada de controller, `services/` não participa de nenhum fluxo, e o CRUD de categorias está no blueprint de relatórios.
Impact: Nenhuma regra pode ser testada ou reutilizada sem HTTP, e cada mudança de relatório ou validação exige editar rotas extensas.
Recommendation: Mover a regra para services e models, criar controllers finos e separar categorias em rotas próprias, sem alterar os caminhos (T-07).

### [MEDIUM] Consultas N+1 e agregação na aplicação
ID: F-07 (AP-11)
File: routes/task_routes.py:16, 41-57, 275-287; routes/user_routes.py:14-23; routes/report_routes.py:19-28, 30-43, 53-68, 161-163
Description: `GET /tasks` consulta usuário e categoria para cada task; `GET /users` acessa `len(u.tasks)` no laço; o resumo consulta as tasks de cada usuário e faz uma contagem por status e prioridade; `GET /categories` conta por categoria; o atraso é contado carregando a tabela inteira.
Impact: O número de consultas cresce com tasks, usuários e categorias, degradando listagens e relatórios.
Recommendation: Usar carregamento antecipado das relações, `GROUP BY` para contagens e filtro de atraso no banco (T-11).

### [MEDIUM] Duplicação de serialização, validação e cálculo de atraso
ID: F-08 (AP-12)
File: routes/task_routes.py:17-39, 71-80, 92-114, 166-184, 283-287; routes/user_routes.py:15-23, 61, 71, 106, 120, 162-180; routes/report_routes.py:34-36, 132-135; models/task.py:23-36, 38-60; utils/helpers.py:19-23, 57-108, 110-111
Description: O cálculo de "atrasada" é reescrito em seis pontos, embora `Task.is_overdue()` exista. Tasks são serializadas à mão apesar de `to_dict()`. Listas de status e papéis e a regex de e-mail se repetem, e `process_task_data` e `validate_email` nunca são chamados.
Impact: Uma correção em um ponto deixa as outras rotas com comportamento divergente.
Recommendation: Uma única implementação de atraso, serialização e validação, com constantes compartilhadas (T-12).

### [MEDIUM] Validação de entrada incompleta
ID: F-09 (AP-13)
File: routes/task_routes.py:92-100, 113, 116-124, 140-144, 167-169, 182, 186-198, 209-213, 260-264; routes/user_routes.py:49, 61, 64, 102-103, 106, 115, 124-125, 191; routes/report_routes.py:173-180, 196-202
Description: Tipos não são verificados: `priority` textual, `title` ou `email` não textual e `tags` com itens não textuais quebram o handler, assim como `int()` direto na query string. `PUT /categories/<id>` usa `data` sem checar se existe, e `name` e `color` não são validados no update. `user_id`/`category_id` falsos (ex.: `0`) escapam da verificação de existência. `active` e `name` aceitam qualquer valor.
Impact: Erros 500 onde caberia 400 e dados inválidos ou referências inexistentes gravados.
Recommendation: Validar presença, tipo e faixa com o mesmo validador no create e no update (T-13).

### [MEDIUM] Tratamento de erros disperso e engolido
ID: F-10 (AP-14)
File: routes/task_routes.py:62-63, 137, 146-154, 204, 217-223, 236-238; routes/user_routes.py:87-90, 130-132, 149-151; routes/report_routes.py:186-188, 207-209, 221-223; utils/helpers.py:46, 49, 88; app.py:9-31
Description: `try/except` repetido por handler, vários `except:` sem tipo, causa descartada na maioria deles e nenhum error handler central. Várias rotas não têm tratamento algum.
Impact: Falhas ficam sem rastro, e erros não capturados saem em formato diferente do JSON `{'error': ...}`.
Recommendation: Exceções de domínio e handler central com log e resposta JSON uniforme (T-14).

### [MEDIUM] API deprecated: datetime.utcnow()
ID: F-11 (AP-15)
File: models/category.py:11; models/task.py:15-16, 52; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-67, 69-70, 74
Description: `datetime.utcnow` é usado como default de colunas e nas comparações de atraso e relatórios. Está obsoleto desde o Python 3.12.
Impact: Avisos de deprecação e quebra em versão futura.
Recommendation: Centralizar em uma função baseada em `datetime.now(timezone.utc)`, convertendo para naive para manter a comparação e o formato atuais (T-15).

### [MEDIUM] API legada do SQLAlchemy: Query.get() e Model.query
ID: F-12 (AP-15)
File: routes/task_routes.py:14, 42, 51, 67, 117, 122, 158, 188, 195, 227, 247, 275-281; routes/user_routes.py:12, 29, 35, 67, 94, 109, 136, 140, 155, 159, 197; routes/report_routes.py:15-30, 46, 48, 53, 56, 105, 109, 159, 163, 192, 213; seed.py:11-13, 94-96
Description: Busca por chave com `Model.query.get(id)` e consultas no estilo legado `Model.query`.
Impact: `Query.get()` emite aviso de legado no SQLAlchemy 2.x, e o estilo antigo dificulta a atualização.
Recommendation: `db.session.get(Model, id)` e `db.session.execute(db.select(Model)...)` (T-15).

### [MEDIUM] Configuração fixa e CORS aberto
ID: F-13 (AP-16)
File: app.py:11-16, 30-34
Description: URI do banco, host e porta são literais; `CORS(app)` libera qualquer origem; não há limite de corpo; a aplicação é montada e `db.create_all()` roda como efeito do import, sem factory.
Impact: Não dá para trocar banco ou porta por ambiente, qualquer site pode chamar a API pelo navegador, e importar `app` (como faz o seed) já toca o banco.
Recommendation: Módulo de configuração por ambiente, factory `create_app`, origens de CORS configuráveis e `MAX_CONTENT_LENGTH` (T-02, T-14).

### [LOW] Magic numbers e strings
ID: F-14 (AP-17)
File: routes/task_routes.py:96, 99, 104, 110, 113, 167, 169, 177, 182; routes/user_routes.py:64, 71, 115, 120; routes/report_routes.py:24-28, 45, 129, 180; models/task.py:11-12, 39, 46; utils/helpers.py:110-116
Description: Limites de título e senha, faixa de prioridade, janela de 7 dias, corte de "alta prioridade", status, papéis e cor padrão aparecem como literais; as constantes de `helpers.py` não são usadas.
Impact: Mudar uma regra exige caçar literais em vários arquivos.
Recommendation: Constantes de domínio em um único módulo (T-16).

### [LOW] Nomes pouco descritivos
ID: F-15 (AP-18)
File: routes/task_routes.py:16, 268, 283; routes/user_routes.py:14, 37, 141, 161; routes/report_routes.py:24-28, 33, 55, 59, 119, 161; models/task.py:45; seed.py:16, 23, 30, 39, 45, 51, 57, 78-79
Description: `t`, `u`, `c`, `p`, `p1` a `p5`, `u1`, `c1` e `td` representam entidades e contagens do domínio.
Impact: Os laços de relatório ficam difíceis de ler e revisar.
Recommendation: Renomear as variáveis internas, mantendo os campos da API (T-16).

### [LOW] print como log
ID: F-16 (AP-19)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39, 41
Description: Eventos e erros saem por `print`. Os `print` do seed são saída de script e ficaram fora.
Impact: Sem nível, horário ou traceback, não dá para filtrar nem diagnosticar erros.
Recommendation: Usar `logging` com níveis (T-16).

### [LOW] Código morto e dependências sem uso
ID: F-17 (AP-20)
File: services/notification_service.py:1-48; utils/helpers.py:1-116; models/task.py:3, 38-60; models/user.py:34-38; app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8; requirements.txt:4-6
Description: `NotificationService` nunca é importado. Nenhuma função de `helpers.py` é chamada (`format_date` e `calculate_percentage` são só importadas). `validate_status`, `validate_priority`, `is_overdue` e `is_admin` não têm chamador. Há imports sem uso (em `app.py`, só `datetime` é usado), e `marshmallow`, `requests` e `python-dotenv` não são importados.
Impact: Sugere funcionalidades (notificação por e-mail, validação) que não existem em execução e aumenta a superfície de dependências.
Recommendation: Remover o que não tem uso ou integrar o que for reaproveitado na refatoração, e limpar o manifesto (T-16).

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| `datetime.utcnow()` / `datetime.utcnow` | models/category.py:11; models/task.py:15-16, 52; routes/task_routes.py:31, 72, 215, 285; routes/user_routes.py:172; routes/report_routes.py:35, 42, 45, 71, 133; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-67, 69-70, 74 | `datetime.now(timezone.utc)` | F-11 |
| `Model.query.get(id)` | routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213 | `db.session.get(Model, id)` | F-12 |
| `Model.query...` (estilo legado) | routes/task_routes.py:14, 247, 275-281; routes/user_routes.py:12, 35, 67, 109, 140, 159, 197; routes/report_routes.py:15-30, 46, 48, 53, 56, 109, 159, 163; seed.py:11-13, 94-96 | `db.session.execute(db.select(Model)...)` | F-12 |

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
Total: 17 findings
================================
