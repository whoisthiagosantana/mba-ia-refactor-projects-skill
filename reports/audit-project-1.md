================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 8 | HIGH: 6 | MEDIUM: 4 | LOW: 4

## Findings

### [CRITICAL] Injeção de SQL
ID: F-01 (AP-01)
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-161, 163-166, 174, 188, 192, 220, 224, 279-281, 289-297
Description: Todas as consultas parametrizáveis são montadas por concatenação, incluindo `email` e `senha` no login, `termo` e `categoria` na busca e os campos de produto e usuário.
Impact: `POST /login` pode ser contornado com aspas no e-mail, `GET /produtos/busca?q=` permite ler a tabela `usuarios`, e um nome com apóstrofo quebra o cadastro.
Recommendation: Usar parâmetros `?` em todas as consultas (T-01).

### [CRITICAL] Segredos e credenciais no código
ID: F-02 (AP-02)
File: app.py:7; controllers.py:289; database.py:76-78
Description: A `SECRET_KEY` (`minha…`) está literal e repetida no health check. O seed cria um admin e dois clientes com senhas fixas e triviais (`admi…`, `1234…`, `senh…`).
Impact: Quem lê o repositório conhece a chave e a senha do administrador.
Recommendation: Ler `SECRET_KEY` e as senhas de seed do ambiente, sem valor padrão versionado; rotacionar os valores publicados (T-02).

### [CRITICAL] God files
ID: F-03 (AP-03)
File: models.py:1-314; controllers.py:1-292; app.py:47-78
Description: `models.py` faz persistência, serialização e regra de negócio de produtos, usuários, pedidos e relatórios. `controllers.py` atende os mesmos domínios e o health check. `app.py` registra rotas e executa SQL.
Impact: Nada é testável isoladamente e qualquer mudança toca arquivos compartilhados por todos os domínios.
Recommendation: Separar em models, services, controllers e rotas por domínio (T-03).

### [CRITICAL] Execução de SQL arbitrário e reset da base sem autenticação
ID: F-04 (AP-04)
File: app.py:47-57, 59-78
Description: `/admin/query` executa o campo `sql` recebido no corpo. `/admin/reset-db` apaga as quatro tabelas. Nenhuma das duas verifica o chamador.
Impact: Qualquer pessoa na rede lê, altera ou destrói todos os dados.
Recommendation: Remover a execução arbitrária, mantendo a rota registrada com resposta 410. Exigir credencial de admin no reset (T-04).

### [CRITICAL] Senhas em texto puro
ID: F-05 (AP-05)
File: models.py:109-111, 126-129; database.py:75-83
Description: A senha é gravada como veio e o login a compara dentro do `WHERE`.
Impact: Um vazamento do `loja.db` entrega todas as contas.
Recommendation: Gravar hash com salt (`werkzeug.security`) e verificar na aplicação (T-05).

### [CRITICAL] Senhas devolvidas pela API
ID: F-06 (AP-06, elevado de HIGH: entrega senhas a qualquer chamador)
File: models.py:83, 99; controllers.py:128-144
Description: `get_todos_usuarios` e `get_usuario_por_id` serializam `senha`, exposta em `GET /usuarios` e `GET /usuarios/<id>`.
Impact: Uma única requisição anônima obtém a senha de todos os usuários, inclusive a do admin.
Recommendation: Retirar `senha` da serialização e restringir as rotas a admin ou ao próprio usuário (T-06, T-09).

### [CRITICAL] Health check expõe a SECRET_KEY
ID: F-07 (AP-06, elevado de HIGH: entrega segredo a qualquer chamador)
File: controllers.py:276-290
Description: `GET /health` devolve `secret_key`, `db_path`, `debug` e `ambiente`.
Impact: A chave da aplicação é pública.
Recommendation: Responder só estado, conexão, contagens e versão (T-06).

### [CRITICAL] Depurador ativo em todas as interfaces
ID: F-08 (AP-16, elevado de MEDIUM: debug com 0.0.0.0 permite execução remota de código)
File: app.py:8, 88
Description: `DEBUG = True` fixo e `app.run(host="0.0.0.0", debug=True)`.
Impact: O depurador interativo do Werkzeug fica acessível pela rede.
Recommendation: Desligar o debug por padrão e controlá-lo por variável de ambiente (T-02).

### [HIGH] Exceções e dados pessoais vazados
ID: F-09 (AP-06)
File: controllers.py:12, 22, 62, 96, 109, 126, 134, 144, 161, 165, 179, 182, 186, 220, 227, 235, 255, 262, 292; app.py:78
Description: `str(e)` é devolvido ao cliente e e-mails de usuários são impressos no cadastro e no login.
Impact: Detalhes do banco e do código chegam ao atacante; dados pessoais vão para os logs.
Recommendation: Handler central com mensagem genérica e log sem dados pessoais (T-14, T-06).

### [HIGH] Regra de negócio no controller e no model
ID: F-10 (AP-07)
File: controllers.py:43-54, 87-90, 208-210, 242-250; models.py:133-169, 235-273; app.py:49-55, 66-76
Description: Validação de produto, notificações e transições de status estão no handler. Cálculo de total, estoque e faixas de desconto estão na camada de dados. O reset está na rota.
Impact: As regras de pedido e desconto não podem ser testadas sem HTTP ou banco.
Recommendation: Mover as regras para services (T-07).

### [HIGH] Conexão global compartilhada entre threads
ID: F-11 (AP-08)
File: database.py:4-10, 86
Description: `db_connection` é global, criada com `check_same_thread=False` e usada por todas as requisições. `get_db` também cria o esquema e o seed.
Impact: O commit de uma requisição grava escritas parciais de outra; testes compartilham estado.
Recommendation: Conexão por requisição (`flask.g`) e inicialização de esquema e seed na factory (T-08).

### [HIGH] Autenticação e autorização ausentes
ID: F-12 (AP-09)
File: app.py:11-30, 47-78; controllers.py:167-186
Description: O login não emite credencial e nenhuma rota verifica quem chama. `usuario_id` do pedido vem do corpo.
Impact: Um anônimo cria, altera e apaga produtos, lê pedidos e relatórios, muda status e compra em nome de outro usuário.
Recommendation: Emitir token assinado no login e aplicar matriz de acesso por rota (pública, autenticada, dono ou admin, admin) (T-09).

### [HIGH] Integridade de pedidos e estoque
ID: F-13 (AP-10)
File: models.py:65-69, 139-168, 279-282; controllers.py:249-250; database.py:36-53
Description: A checagem de estoque é separada da baixa e não há rollback. O mesmo produto repetido nos itens passa na checagem. Cancelar um pedido só imprime "Devolver estoque". Apagar um produto deixa itens órfãos, sem chaves estrangeiras.
Impact: Estoque negativo, pedidos gravados pela metade e estoque perdido em cancelamentos.
Recommendation: Transação única com baixa condicional e rollback, devolução de estoque no cancelamento e proteção do histórico na exclusão (T-10).

### [HIGH] Validação de entrada incompleta
ID: F-14 (AP-13, elevado de MEDIUM: quantidade negativa corrompe estoque e faturamento)
File: controllers.py:43-50, 87-90, 118-121, 146-160, 169-171, 196-203, 239-245
Description: A quantidade do item não é validada. Tipos de `preco` e `estoque` não são conferidos. O update valida menos que o create. `float()` é aplicado direto na query string. `dados` nulo não é tratado no login e no status. E-mail duplicado é aceito e o usuário do pedido não é verificado.
Impact: Um item com quantidade negativa aumenta o estoque e gera total negativo; entradas inválidas viram erro 500.
Recommendation: Validar presença, tipo e faixa em um só lugar e responder 400 (T-13).

### [MEDIUM] Consultas N+1 e agregação repetida
ID: F-15 (AP-11)
File: models.py:139-166, 174-200, 206-232, 239-254
Description: Há uma consulta por pedido e outra por item nas listagens, e cinco consultas separadas no relatório.
Impact: A latência de `GET /pedidos` cresce com o número de pedidos e itens.
Recommendation: Usar `JOIN` e `GROUP BY` (T-11).

### [MEDIUM] Código duplicado
ID: F-16 (AP-12)
File: models.py:12-21, 31-40, 304-313; models.py:79-86, 95-102; models.py:178-199, 211-231; controllers.py:30-46, 74-90
Description: A serialização de produto aparece três vezes, as de usuário e pedido duas, e a validação de produto é repetida entre create e update.
Impact: Correções ficam divergentes; o update já não valida nome nem categoria.
Recommendation: Extrair um serializador e um validador por entidade (T-12).

### [MEDIUM] Tratamento de erros disperso
ID: F-17 (AP-14)
File: controllers.py:6-12, 15-22, 25-62, 65-96, 99-109, 112-126, 129-144, 147-165, 168-186, 189-220, 223-235, 238-262, 265-292; controllers.py:245-252
Description: Cada handler repete `try/except Exception` e não há handler central. A atualização de status responde sucesso para pedido inexistente.
Impact: Erros de cliente viram 500 e operações sem efeito parecem bem-sucedidas.
Recommendation: Exceções de domínio, `errorhandler` central e 404 para pedido inexistente (T-14).

### [MEDIUM] CORS aberto e configuração fixa
ID: F-18 (AP-16)
File: app.py:9, 88; database.py:5; controllers.py:285-288
Description: `CORS(app)` libera qualquer origem, não há limite de corpo, e porta, caminho do banco e ambiente são literais.
Impact: Qualquer site pode chamar a API pelo navegador e mudar de ambiente exige editar código.
Recommendation: Configuração por ambiente, origens permitidas e `MAX_CONTENT_LENGTH` (T-02, T-14).

### [LOW] Magic numbers e strings
ID: F-19 (AP-17)
File: controllers.py:47-52, 242, 285; models.py:247-262; app.py:36, 88
Description: Limites de nome, categorias, status, faixas de desconto, versão e porta aparecem soltos na lógica.
Impact: Mudar uma regra exige caçar literais.
Recommendation: Constantes nomeadas (T-16).

### [LOW] Nomes ruins
ID: F-20 (AP-18)
File: controllers.py:14, 56, 64, 98, 136, 160; models.py:24, 54, 65, 89, 187-193, 219-225
Description: `id` sombreia o builtin e há `cursor2` e `cursor3`.
Impact: Leitura mais difícil.
Recommendation: Nomes descritivos, sem mudar campos da API (T-16).

### [LOW] print como log
ID: F-21 (AP-19)
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
Description: Eventos, erros e o "envio" de e-mail, SMS e push são `print`.
Impact: Não há nível nem filtro de log, e as notificações parecem existir sem existir.
Recommendation: Usar `logging` e isolar as notificações em um service (T-16).

### [LOW] Imports sem uso
ID: F-22 (AP-20)
File: models.py:2; database.py:2
Description: `sqlite3` em `models.py` e `os` em `database.py` são importados e não usados.
Impact: Ruído.
Recommendation: Remover (T-16).

## Deprecated APIs
Nenhuma encontrada. Verificado: `datetime.utcnow()`, `utcfromtimestamp()`, `before_first_request`, `FLASK_ENV`, `flask.json.JSONEncoder`, `imp`, `distutils`, `asyncio.get_event_loop()`.

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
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
| GET | / | app.py:32 |
| POST | /admin/reset-db | app.py:47 |
| POST | /admin/query | app.py:59 |

================================
Total: 22 findings
================================
