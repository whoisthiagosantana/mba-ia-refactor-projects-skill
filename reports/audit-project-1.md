# Auditoria — Projeto 1 (code-smells-project)

Saída das Fases 1 e 2 da skill `refactor-arch`, executada com o Claude Code (Sonnet) em 03/12/2026.

================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.1.1
Dependencies:  flask==3.1.1, flask-cors==5.0.1 (sqlite3 da biblioteca padrão)
Domain:        API de e-commerce: produtos, usuários (com login), pedidos com itens e relatório de vendas
Architecture:  Camadas nominais. Há `models.py` e `controllers.py`, mas cada um acumula todos os domínios; models têm regra de negócio, controllers e entry point executam SQL
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido
Routes:        19 endpoints
================================

**Arquivos analisados:** `app.py` (88), `controllers.py` (292), `models.py` (314), `database.py` (86). Também li `requirements.txt` e `README.md`.

**Estrutura atual:** a aplicação nasce em `app.py`, com a configuração fixa no código. Os erros são tratados com `try/except` em cada handler e não há testes. O banco é SQLite persistente (`loja.db`), com esquema e seed criados na primeira chamada a `get_db()`.

**Inventário de rotas**

| # | Método | Rota | Handler | Origem | Entrada | Observação |
|---|---|---|---|---|---|---|
| 1 | GET | `/` | `index` | app.py:32 | — | |
| 2 | GET | `/produtos` | `listar_produtos` | app.py:11 | — | |
| 3 | GET | `/produtos/busca` | `buscar_produtos` | app.py:12 | query: q, categoria, preco_min, preco_max | |
| 4 | GET | `/produtos/<int:id>` | `buscar_produto` | app.py:13 | id | |
| 5 | POST | `/produtos` | `criar_produto` | app.py:14 | nome, preco, estoque, descricao, categoria | escrita |
| 6 | PUT | `/produtos/<int:id>` | `atualizar_produto` | app.py:15 | id + mesmo body | escrita |
| 7 | DELETE | `/produtos/<int:id>` | `deletar_produto` | app.py:16 | id | destrutiva |
| 8 | GET | `/usuarios` | `listar_usuarios` | app.py:18 | — | |
| 9 | GET | `/usuarios/<int:id>` | `buscar_usuario` | app.py:19 | id | |
| 10 | POST | `/usuarios` | `criar_usuario` | app.py:20 | nome, email, senha | escrita |
| 11 | POST | `/login` | `login` | app.py:21 | email, senha | |
| 12 | POST | `/pedidos` | `criar_pedido` | app.py:23 | usuario_id, itens[] | escrita |
| 13 | GET | `/pedidos` | `listar_todos_pedidos` | app.py:24 | — | |
| 14 | GET | `/pedidos/usuario/<int:usuario_id>` | `listar_pedidos_usuario` | app.py:25 | usuario_id | |
| 15 | PUT | `/pedidos/<int:pedido_id>/status` | `atualizar_status_pedido` | app.py:26 | status | escrita |
| 16 | GET | `/relatorios/vendas` | `relatorio_vendas` | app.py:28 | — | |
| 17 | GET | `/health` | `health_check` | app.py:30 | — | |
| 18 | POST | `/admin/reset-db` | `reset_database` | app.py:47 | — | administrativa, destrutiva |
| 19 | POST | `/admin/query` | `executar_query` | app.py:59 | sql | administrativa, destrutiva |

================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 8 | HIGH: 5 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] Injeção de SQL em praticamente todo o acesso a dados
ID: F-01 (AP-01)
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-161, 163-166, 174, 188, 192, 220, 224, 279-281, 289-297
Description: As consultas são montadas por concatenação, como em "SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'" e nos filtros LIKE de buscar_produtos.
Impact: É possível entrar em /login sem senha, ler a tabela de usuários pela busca de produtos e alterar dados nos cadastros. Um nome com apóstrofo também quebra o INSERT.
Recommendation: Usar consultas parametrizadas (?) em todo o acesso a dados (T-01).

### [CRITICAL] Superfície perigosa exposta: SQL arbitrário e reset da base
ID: F-02 (AP-04)
File: app.py:47-57, 59-78
Description: POST /admin/query executa o campo "sql" recebido no corpo. POST /admin/reset-db apaga as quatro tabelas. Nenhuma das duas exige autenticação.
Impact: Qualquer pessoa com acesso à rede lê, altera ou destrói toda a base com uma requisição.
Recommendation: Eliminar a execução de SQL arbitrário e proteger as rotas administrativas com credencial vinda do ambiente, desabilitadas por padrão (T-04).

### [CRITICAL] Segredo e credenciais no código
ID: F-03 (AP-02)
File: app.py:7; controllers.py:289; database.py:75-79
Description: SECRET_KEY fixa ("minha-ch…"), repetida como literal em health_check. O seed cria uma conta admin e duas contas de cliente com senhas fracas escritas no código.
Impact: Quem lê o repositório conhece a chave da aplicação e a senha do administrador. Trocar a chave exige alterar dois arquivos e fazer deploy.
Recommendation: Ler a chave do ambiente, documentar em .env.example e tirar as senhas reais do seed (T-02).

### [CRITICAL] Senhas armazenadas e comparadas em texto puro
ID: F-04 (AP-05)
File: database.py:30, 75-83; models.py:109-111, 122-129
Description: A coluna senha recebe o valor original no seed e em criar_usuario. login_usuario compara a senha dentro da própria consulta.
Impact: Um vazamento de loja.db entrega todas as contas, inclusive a de administrador.
Recommendation: Gravar hash com salt (werkzeug.security) e verificar na aplicação, tratando os registros já existentes (T-05).

### [CRITICAL] Senhas devolvidas pela API
ID: F-05 (AP-06, elevado de HIGH: a resposta entrega senhas a qualquer chamador)
File: models.py:79-86, 95-102; controllers.py:128-134, 136-142
Description: get_todos_usuarios e get_usuario_por_id serializam o campo "senha", devolvido por GET /usuarios e GET /usuarios/<id>.
Impact: Uma única requisição anônima lista e-mail e senha de todos os usuários.
Recommendation: Serializar usuários sem o campo senha (T-06).

### [CRITICAL] /health expõe a SECRET_KEY e a configuração interna
ID: F-06 (AP-06, elevado de HIGH: a resposta entrega o segredo a qualquer chamador)
File: controllers.py:276-290
Description: A resposta inclui "secret_key", "db_path", "debug" e "ambiente".
Impact: Qualquer chamador obtém a chave da aplicação e o nome do arquivo do banco.
Recommendation: Devolver somente status, conexão, contagens e versão (T-06).

### [CRITICAL] Depurador ligado em 0.0.0.0 e configuração de runtime insegura
ID: F-07 (AP-16, elevado de MEDIUM: debug com host 0.0.0.0 permite execução remota de código)
File: app.py:8, 9, 88
Description: DEBUG = True e app.run(host="0.0.0.0", port=5000, debug=True) fixos. CORS(app) libera qualquer origem, não há limite de tamanho de corpo e a porta não é configurável.
Impact: O depurador do Werkzeug fica acessível pela rede e qualquer site pode chamar a API pelo navegador.
Recommendation: Ler debug, host, porta e origens CORS do ambiente, com debug desligado por padrão, e definir MAX_CONTENT_LENGTH (T-02, T-14).

### [CRITICAL] God file: um módulo para todos os domínios
ID: F-08 (AP-03)
File: models.py:1-314; controllers.py:1-292
Description: models.py reúne persistência, serialização e regras de negócio de produtos, usuários, pedidos e relatórios. controllers.py atende os mesmos domínios, além do health check.
Impact: Não dá para testar um domínio isoladamente, e qualquer mudança mexe em arquivos compartilhados por toda a API.
Recommendation: Separar models, services e controllers por domínio (T-03).

### [HIGH] Mensagens de exceção devolvidas ao cliente
ID: F-09 (AP-06)
File: controllers.py:12, 22, 62, 96, 109, 126, 134, 144, 165, 186, 220, 227, 235, 255, 262, 292; app.py:78
Description: Os handlers respondem com str(e).
Impact: Erros do SQLite revelam estrutura de consultas e tabelas, o que facilita explorar a injeção.
Recommendation: Responder com mensagem genérica no erro 500 e registrar o detalhe no log (T-06, T-14).

### [HIGH] Regra de negócio e SQL fora da camada correta
ID: F-10 (AP-07)
File: models.py:137-146, 169, 235-273; controllers.py:43-54, 208-210, 247-250, 264-275; app.py:49-55, 66-76
Description: A camada de dados calcula total, valida estoque e aplica faixas de desconto. Os controllers validam regras de produto, simulam e-mail, SMS e push e executam SQL no health check. O entry point também executa SQL.
Impact: Cálculo de pedido e de desconto não pode ser reutilizado nem testado sem banco ou HTTP.
Recommendation: Mover as regras para services e o SQL para models; manter controllers finos (T-07).

### [HIGH] Conexão global mutável e compartilhada entre threads
ID: F-11 (AP-08)
File: database.py:4-5, 7-11, 86
Description: db_connection é uma global criada sob demanda com check_same_thread=False e usada por todas as requisições. get_db() também cria esquema e seed.
Impact: Requisições simultâneas dividem a mesma transação: o commit de uma pode gravar escritas incompletas de outra. Testes não conseguem trocar o banco.
Recommendation: Usar uma conexão por requisição (flask.g), com caminho configurável e inicialização do esquema separada (T-08).

### [HIGH] Autenticação e autorização ausentes
ID: F-12 (AP-09)
File: app.py:14-16, 18-19, 24-26, 28; controllers.py:167-183
Description: O login devolve os dados do usuário, mas não gera credencial. Nenhuma rota verifica identidade ou papel, incluindo escrita de produtos, listagem de usuários e pedidos, mudança de status e relatório.
Impact: Qualquer pessoa altera o catálogo, vê pedidos de outros clientes e aprova ou cancela pedidos.
Recommendation: Emitir token assinado no login e exigir autenticação e papel nas rotas sensíveis (T-09).

### [HIGH] Integridade de pedidos e cadastros sem garantia
ID: F-13 (AP-10)
File: models.py:65-70, 122-131, 133-169, 275-283; database.py:26-53; controllers.py:249-250
Description: criar_pedido não tem rollback, e a checagem de estoque (139-146) é separada da baixa (163-166). O mesmo produto repetido no pedido passa na checagem item a item. Excluir produto deixa itens órfãos. Não há chave estrangeira, e-mail único nem verificação de usuario_id. Cancelar um pedido só imprime "Devolver estoque".
Impact: O estoque pode ficar negativo, uma falha no meio do pedido deixa escritas pendentes que o próximo commit grava, e o estoque de pedidos cancelados é perdido.
Recommendation: Fazer o pedido em transação com baixa condicional de estoque, validar referências, devolver estoque no cancelamento e tratar a exclusão de produto com pedidos (T-10).

### [MEDIUM] Consultas N+1 e contagens em sequência
ID: F-14 (AP-11)
File: models.py:139-146, 154-156, 177-193, 209-225, 239-254; controllers.py:269-274
Description: As listagens de pedidos consultam itens por pedido e nome do produto por item. criar_pedido consulta cada produto duas vezes. O relatório faz cinco consultas sobre a mesma tabela.
Impact: GET /pedidos executa 1 + pedidos + itens consultas, e a latência cresce com o histórico.
Recommendation: Usar JOIN para pedidos e itens e agregação condicional no relatório (T-11).

### [MEDIUM] Duplicação de serialização, consultas e validação
ID: F-15 (AP-12)
File: models.py:12-21, 31-40, 304-313; 79-86, 95-102, 114-119; 171-201, 203-233; controllers.py:30-46, 74-90
Description: O mapeamento de produto aparece três vezes e o de usuário, três. get_pedidos_usuario e get_todos_pedidos repetem o mesmo bloco, e criar e atualizar produto repetem as validações.
Impact: As cópias já divergiram: a atualização não valida tamanho do nome nem categoria.
Recommendation: Centralizar serializadores, a montagem de pedidos e um validador de produto (T-12).

### [MEDIUM] Validação de entrada ausente ou incompleta
ID: F-16 (AP-13)
File: controllers.py:43-50, 74-90, 118-123, 146-160, 169-174, 195-203, 239-240; app.py:61-62
Description: Não há checagem de tipo em preco, estoque e nome. float() é aplicado direto na query string. O corpo é usado sem verificar se existe em login, status e admin. Os itens do pedido não são validados, o e-mail não tem formato conferido e `if preco_max:` ignora o valor 0.
Impact: Entradas malformadas geram 500 em vez de 400. Uma quantidade negativa cria pedido com total negativo e aumenta o estoque.
Recommendation: Validar corpo, tipos e limites antes da regra de negócio, igual na criação e na atualização (T-13).

### [MEDIUM] Tratamento de erros repetido e sucesso sem efeito
ID: F-17 (AP-14)
File: controllers.py:6-12, 15-22, 25-62, 65-96, 99-109, 112-126, 129-134, 137-144, 147-165, 168-186, 189-220, 223-227, 230-235, 238-255, 258-262, 265-292; controllers.py:245-252; models.py:279-283
Description: Cada handler tem seu próprio try/except Exception e não há handler central. atualizar_status_pedido não verifica se o pedido existe.
Impact: Os formatos de erro variam (com e sem "sucesso"), e atualizar um pedido inexistente responde 200 "Status atualizado".
Recommendation: Criar exceções de domínio com handler central e responder 404 quando nada for alterado (T-14).

### [LOW] Magic numbers e strings
ID: F-18 (AP-17)
File: controllers.py:47-50, 52, 242, 247-249, 285-286; models.py:247-253, 257-262; app.py:35, 85, 88
Description: Limites de nome, categorias, status, faixas e percentuais de desconto, versão, ambiente e porta são literais no meio da lógica.
Impact: Mudar uma regra exige caçar literais, e /health informa "producao" e versão fixas, sem relação com o ambiente real.
Recommendation: Extrair constantes de domínio e configuração (T-16).

### [LOW] Nomes ruins e builtin sombreado
ID: F-19 (AP-18)
File: controllers.py:14, 56, 64, 98, 136, 160; models.py:24, 54, 65, 89, 187, 191, 219, 223; app.py:13, 15, 16, 19
Description: id é usado como parâmetro e variável, e os cursores se chamam cursor2 e cursor3.
Impact: O builtin fica escondido nesses escopos e os laços aninhados ficam difíceis de ler.
Recommendation: Renomear para produto_id, usuario_id e nomes que digam a função, sem mudar campos da API (T-16).

### [LOW] print como log e notificações simuladas
ID: F-20 (AP-19)
File: app.py:56, 83-86; controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
Description: Eventos e erros saem por print, inclusive e-mails de usuários no cadastro e no login. E-mail, SMS e push são simulados com print no handler.
Impact: Não há nível nem stack trace, dados pessoais vão para a saída padrão e as notificações parecem enviadas sem existir.
Recommendation: Usar logging, sem dados pessoais, e isolar as notificações em um service (T-16).

### [LOW] Código morto
ID: F-21 (AP-20)
File: models.py:2, 63, 70, 283; database.py:2; controllers.py:268
Description: Os imports sqlite3 (models.py) e os (database.py) não são usados. Os `return True` de atualizar_produto, deletar_produto e atualizar_status_pedido nunca são lidos. O SELECT 1 do health é redundante com as contagens seguintes.
Impact: Ruído que sugere um tratamento de retorno inexistente.
Recommendation: Remover (T-16).

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| Nenhuma encontrada. Verificado: `datetime.utcnow()`/`utcfromtimestamp()`, `before_first_request`, `FLASK_ENV`, `flask.json.JSONEncoder`, `imp`, `distutils`, `asyncio.get_event_loop()`, `Query.get()` (busca textual nos .py e leitura do código) | — | — | — |

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
| GET | / | app.py:32 |
| GET | /produtos | app.py:11 |
| GET | /produtos/busca | app.py:12 |
| GET | /produtos/<int:id> | app.py:13 |
| POST | /produtos | app.py:14 |
| PUT | /produtos/<int:id> | app.py:15 |
| DELETE | /produtos/<int:id> | app.py:16 |
| GET | /usuarios | app.py:18 |
| GET | /usuarios/<int:id> | app.py:19 |
| POST | /usuarios | app.py:20 |
| POST | /login | app.py:21 |
| POST | /pedidos | app.py:23 |
| GET | /pedidos | app.py:24 |
| GET | /pedidos/usuario/<int:usuario_id> | app.py:25 |
| PUT | /pedidos/<int:pedido_id>/status | app.py:26 |
| GET | /relatorios/vendas | app.py:28 |
| GET | /health | app.py:30 |
| POST | /admin/reset-db | app.py:47 |
| POST | /admin/query | app.py:59 |

================================
Total: 21 findings
================================

Nenhum arquivo foi modificado e a aplicação não foi executada nas Fases 1 e 2.

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
