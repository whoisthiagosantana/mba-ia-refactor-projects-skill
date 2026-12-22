# Skill `refactor-arch` — auditoria e refatoração arquitetural automatizada

Entrega do desafio "Criação de Skills" sobre o repositório base `devfullcycle/mba-ia-refactor-projects-skill`.

Ferramenta: **Claude Code**. O Claude Code (Sonnet) fez a análise manual e escreveu a skill. A execução foi feita depois, também com o Claude Code (Sonnet), em modo não interativo, com uma sessão nova por projeto e sem o contexto de quem a escreveu. O trabalho foi conduzido por um coordenador Claude Opus, que revisou os relatórios e deu a confirmação da Fase 2. A skill passou por uma segunda iteração (seção B) e os resultados são da segunda rodada.

| Projeto | Stack | Domínio |
|---|---|---|
| `code-smells-project/` | Python, Flask 3.1.1, SQLite | API de e-commerce |
| `ecommerce-api-legacy/` | Node.js, Express 4, SQLite em memória | LMS com checkout |
| `task-manager-api/` | Python, Flask 3.0.0, Flask-SQLAlchemy | Gerenciador de tarefas |

---

## A) Análise Manual

Análise feita por leitura do código original (commit `6d1ce62`). Os números de linha se referem a esse commit.

### Projeto 1 — `code-smells-project`

| # | Sev. | Problema | Arquivo:linhas | Por que importa |
|---|---|---|---|---|
| 1.1 | CRITICAL | SQL montado por concatenação, inclusive no login | `models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-166, 174, 188, 192, 220, 224, 279-281, 289-297` | Permite bypass de login e leitura ou destruição da base |
| 1.2 | CRITICAL | Rotas administrativas sem autenticação, uma delas executa SQL arbitrário | `app.py:47-57, 59-78` | Qualquer pessoa na rede controla o banco |
| 1.3 | CRITICAL | `SECRET_KEY` no código e devolvida pelo `/health` | `app.py:7`; `controllers.py:285-290` | O segredo está no repositório e em uma resposta pública |
| 1.4 | CRITICAL | Senhas em texto puro, devolvidas na listagem e na consulta de usuários | `database.py:75-83`; `models.py:83, 99, 109-111, 122-131` | Entrega todas as contas a quem chamar `GET /usuarios` |
| 1.5 | CRITICAL | `debug=True` fixo com `host="0.0.0.0"` | `app.py:8, 88` | O depurador interativo permite execução de código remoto |
| 1.6 | HIGH | Conexão global mutável compartilhada entre threads | `database.py:4-11` | Condição de corrida entre requisições; impede testes isolados |
| 1.7 | HIGH | Regra de negócio na camada de dados e no controller (total do pedido, faixas de desconto, notificações) | `models.py:133-169, 256-262`; `controllers.py:208-210, 247-250` | Regra não testável sem banco e HTTP |
| 1.8 | HIGH | Estoque validado em um laço e baixado em outro, sem transação protegida | `models.py:139-168` | Item repetido ou pedido concorrente deixa estoque negativo; erro no meio deixa a escrita pendente na conexão global |
| 1.9 | MEDIUM | Consultas N+1 ao listar pedidos | `models.py:171-201, 203-233` | Uma consulta por pedido e outra por item |
| 1.10 | MEDIUM | Mapeamento de linhas e montagem de pedidos duplicados | `models.py:12-21, 31-40, 304-313; 178-200, 211-232` | Correções precisam ser repetidas |
| 1.11 | MEDIUM | Validação incompleta: tipos não conferidos, `float()` sem tratamento, corpo ausente | `controllers.py:43-50, 87-90, 118-121, 169-171, 239-240`; `app.py:61-62` | Entrada inválida vira erro 500; update aceita o que o create recusa |
| 1.12 | LOW | Limites, categorias, status e faixas de desconto como literais soltos | `controllers.py:47-52, 242`; `models.py:257-262` | Regra escondida e fácil de divergir |
| 1.13 | LOW | `print` usado como log e como "envio" de e-mail, SMS e push | `controllers.py:8, 11, 57, 161, 179, 182, 208-210` | Sem nível, contexto ou destino configurável |
| 1.14 | LOW | Imports sem uso, `id` sombreando o builtin, `cursor2`/`cursor3` | `models.py:2, 24, 187, 191`; `database.py:2`; `controllers.py:14, 56` | Ruído na leitura |

### Projeto 2 — `ecommerce-api-legacy`

| # | Sev. | Problema | Arquivo:linhas | Por que importa |
|---|---|---|---|---|
| 2.1 | CRITICAL | Credenciais de banco, chave de gateway "live" e usuário SMTP no código | `src/utils.js:1-7` | Vazam com o repositório |
| 2.2 | CRITICAL | Número do cartão e chave do gateway escritos no log | `src/AppManager.js:45` | Dado de pagamento exposto a quem lê logs |
| 2.3 | CRITICAL | "Criptografia" caseira de senha e senha padrão `123456` | `src/utils.js:17-23`; `src/AppManager.js:18, 68` | Resultado trivial de reverter e com colisões; contas criadas com senha conhecida |
| 2.4 | CRITICAL | God class: banco, esquema, seed, rotas, pagamento e relatório na mesma classe | `src/AppManager.js:1-141` | Nada é testável isoladamente |
| 2.5 | HIGH | Relatório financeiro e exclusão de usuário sem autenticação | `src/AppManager.js:80, 131` | Dados financeiros e exclusão abertos |
| 2.6 | HIGH | Checkout sem transação e exclusão que deixa órfãos; usuário é criado mesmo com pagamento recusado | `src/AppManager.js:46-72, 131-137` | Matrícula sem pagamento e base inconsistente |
| 2.7 | HIGH | Cache global mutável sem limite nem leitor | `src/utils.js:9-15, 25` | Cresce indefinidamente |
| 2.8 | HIGH | Decisão de pagamento e fluxo de matrícula dentro do handler da rota | `src/AppManager.js:28-78` | Regra central presa ao HTTP |
| 2.9 | MEDIUM | N+1 em três níveis no relatório, com contadores manuais | `src/AppManager.js:83-127` | Lento e com ordem não determinística |
| 2.10 | MEDIUM | Erros ignorados nos callbacks e sucesso falso na exclusão | `src/AppManager.js:57-58, 92-93, 104-106, 133-135` | Um erro no relatório derruba o processo ou trava a resposta |
| 2.11 | MEDIUM | Validação mínima: tipos não conferidos; `cc.startsWith` quebra com cartão numérico | `src/AppManager.js:29-35, 46` | Exceção dentro de callback encerra o processo |
| 2.12 | MEDIUM | Callbacks aninhados e pacotes marcados como `deprecated` no lockfile (transitivos) | `src/AppManager.js:37-77`; `package-lock.json:37, 164, 767, 831, 1078, 1482, 1573, 1722, 2117` | Manutenção difícil e dependências sem suporte |
| 2.13 | LOW | Nomes `u`, `e`, `p`, `cid`, `cc` | `src/AppManager.js:29-33` | Esconde o significado |
| 2.14 | LOW | Prefixo de cartão, iterações do hash e porta como magic numbers | `src/AppManager.js:46`; `src/utils.js:6, 19, 22` | Regra sem nome |
| 2.15 | LOW | Código e configuração sem uso (`totalRevenue`, `dbUser`, `dbPass`, `smtpUser`) | `src/utils.js:2-5, 10, 25`; `src/AppManager.js:2` | Ruído e segredo desnecessário |

### Projeto 3 — `task-manager-api`

| # | Sev. | Problema | Arquivo:linhas | Por que importa |
|---|---|---|---|---|
| 3.1 | CRITICAL | Senha com MD5 sem salt | `models/user.py:27-32` | Quebrável por tabela pronta |
| 3.2 | CRITICAL | Hash da senha devolvido nas respostas | `models/user.py:21`; `routes/user_routes.py:33, 85-86, 129, 209` | Expõe o material de ataque pela própria API |
| 3.3 | CRITICAL | `SECRET_KEY` e senha SMTP no código | `app.py:13`; `services/notification_service.py:7-10` | Segredos no repositório |
| 3.4 | CRITICAL | `debug=True` com `host='0.0.0.0'` | `app.py:34` | Execução remota pelo depurador |
| 3.5 | HIGH | Token falso, nenhuma rota protegida e papel `admin` aceito do corpo | `routes/user_routes.py:52, 71-78, 119-122, 207-211` | Qualquer pessoa vira administrador |
| 3.6 | HIGH | Rotas com validação, regra, relatório e persistência; não há camada de controller | `routes/task_routes.py:85-154, 156-223`; `routes/report_routes.py:12-101` | Regra não testável e acoplada ao HTTP |
| 3.7 | MEDIUM | Consultas N+1 | `routes/task_routes.py:41-57`; `routes/report_routes.py:53-68, 161-164`; `routes/user_routes.py:22` | Custo cresce com o volume |
| 3.8 | MEDIUM | Cálculo de "atrasada" e serialização repetidos, apesar de existirem `is_overdue` e `to_dict` | `models/task.py:23-36, 50-60`; `routes/task_routes.py:17-39, 71-80, 283-287`; `routes/user_routes.py:162-180`; `routes/report_routes.py:33-37, 132-135` | Cópias divergem |
| 3.9 | MEDIUM | APIs obsoletas: `Query.get()` (usar `db.session.get`) e `datetime.utcnow()` (usar `datetime.now(timezone.utc)`) | `Query.get`: `routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227`; `routes/user_routes.py:29, 94, 136, 155`; `routes/report_routes.py:105, 192, 213`. `utcnow`: `models/task.py:15-16, 52`; `models/user.py:14`; `models/category.py:11`; `routes/task_routes.py:31, 72, 215, 285`; `routes/user_routes.py:172`; `routes/report_routes.py:35, 42, 45, 71, 133`; `services/notification_service.py:35`; `utils/helpers.py:38`; `seed.py:66-67, 69-70, 74` | Avisos de depreciação e quebra futura |
| 3.10 | MEDIUM | Validação ausente: prioridade em texto, `int()` em query string, corpo ausente no update de categoria | `routes/task_routes.py:113, 182, 260-264`; `routes/report_routes.py:196-202` | Erro 500 no lugar de 400 |
| 3.11 | MEDIUM | `except:` sem tipo engolindo erros | `routes/task_routes.py:62, 137, 204, 236`; `routes/user_routes.py:130, 149`; `routes/report_routes.py:186, 207, 221` | Falha sem diagnóstico |
| 3.12 | LOW | Imports sem uso | `app.py:7`; `routes/task_routes.py:7`; `routes/user_routes.py:6`; `routes/report_routes.py:7-8`; `utils/helpers.py:3-7` | Ruído |
| 3.13 | LOW | Código e dependências mortos (`NotificationService`, `process_task_data`, `marshmallow`, `requests`, `python-dotenv`) | `services/notification_service.py:4-48`; `utils/helpers.py:57-108`; `requirements.txt:4-6` | Aparência de camada que não existe |
| 3.14 | LOW | Magic numbers e listas repetidas com constantes já definidas; nomes `p1`…`p5`; `print` como log | `utils/helpers.py:110-116`; `routes/task_routes.py:96-114, 149`; `routes/report_routes.py:24-28`; `routes/user_routes.py:64, 71, 83` | Divergência silenciosa |

---

## B) Construção da Skill

### Estrutura e decisões de design

```
<projeto>/.claude/skills/refactor-arch/
├── SKILL.md                              # fluxo das 3 fases, regras, portão de fechamento e formatos de saída
└── references/
    ├── 01-project-analysis.md            # detecção de stack, banco, arquitetura, inventário de rotas
    ├── 02-anti-patterns-catalog.md       # 20 anti-patterns com sinais, severidade e APIs deprecated
    ├── 03-audit-report-template.md       # formato do relatório e pergunta de confirmação
    ├── 04-mvc-architecture.md            # camadas, dependências, contrato público, matriz de acesso
    └── 05-refactoring-playbook.md        # 16 transformações com antes/depois
```

- **`SKILL.md` contém o processo; as referências contêm o conhecimento.** Cada referência é lida só na fase que a usa.
- **Parada da Fase 2 explícita:** o turno termina depois da pergunta, inclusive em sessão não interativa. As Fases 1 e 2 são somente leitura; o relatório só é salvo em arquivo depois da confirmação.
- **Linha de base antes de refatorar:** a Fase 3 exercita o código original, chama todas as rotas e compara depois. Sem isso, "continua funcionando" não é verificável.
- **Precedência:** fechar um achado CRITICAL ou HIGH vale mais que repetir o comportamento do original. Rotas, nomes de campos e status de sucesso para quem tem permissão são preservados; o que muda por segurança ou correção é listado em "Intentional behaviour changes".
- **Execução arbitrária é removida:** a rota continua registrada e responde `410 Gone`, sem variável ou modo que a religue. 410 e não 404, para que o caminho do inventário continue respondendo e diga que a operação foi retirada de propósito.
- **Matriz de acesso por rota:** pública, autenticada, dono ou admin, admin ou removida, com token verificado no servidor e negação por padrão.
- **Caminho do relatório como argumento** (`/refactor-arch <caminho>`), para a skill não carregar nomes específicos deste desafio.

### Anti-patterns incluídos e por quê

| Severidade | Itens | Motivo |
|---|---|---|
| CRITICAL (5) | injeção; segredo no código; god class; superfície perigosa exposta; senha insegura | Comprometem dados ou anulam a separação de responsabilidades |
| HIGH (5) | exposição de dado sensível; regra no controller; estado global; autenticação falsa ou ausente; integridade quebrada | Violam MVC/SOLID ou corrompem dados |
| MEDIUM (6) | N+1; duplicação; validação; tratamento de erros; **API deprecated**; configuração insegura | Padronização e desempenho |
| LOW (4) | magic numbers; nomes; `print` como log; código morto | Legibilidade |

Os itens saíram dos problemas da análise manual, generalizados em sinais de detecção que não citam nomes dos três projetos. A severidade da tabela é a base; o relatório pode elevar ou reduzir um achado e diz por quê.

### Segunda iteração

A primeira rodada foi entregue e voltou com "Revisão Necessária": a Fase 3 não fechava todo CRITICAL/HIGH apontado na Fase 2. No `task-manager-api`, o token do login passou a ser assinado, mas nenhuma rota o verificava, e ainda era possível trocar a senha de outra conta. No `code-smells-project`, `/admin/query` continuava executando SQL quando habilitada. A causa estava em regras da própria skill. A skill foi corrigida (commit `6a43df4`), os três projetos voltaram ao código original (`4d1268f`) e as três fases foram executadas de novo. Os resultados da seção C são dessa segunda rodada.

| Onde | Antes | Depois |
|---|---|---|
| `04`, precedência | preservar o comportamento, implicitamente acima do resto | fechar CRITICAL/HIGH vem primeiro; o fluxo legítimo continua |
| `04`, execução arbitrária | rota desligada, religável por flag e token | removida: 410 para todos e código apagado |
| `04`, rotas administrativas | token só se `ADMIN_TOKEN` estivesse definido; sem ele, abertas com aviso | usuário admin ou `ADMIN_TOKEN`; sem credencial, negam |
| `04`, rotas comuns | não exigir autenticação onde o original não exigia | matriz de acesso; assinatura e expiração verificadas; dono ou admin; papel lido do banco; cadastro ignora papel; 401 × 403 |
| `04`, o que preservar | status e dados de seed, sem ressalva | status de sucesso para o autorizado; registros do seed sim, senhas literais não |
| `05`, T-04 | "neutralizar": desligada por padrão | remove a execução e exige admin no apagamento |
| `05`, T-09 | apenas assinar o token | middleware que verifica token, papel e posse, em Python e Express |
| `05`, T-05 | seed com hash | idem, com senhas vindas do ambiente |
| `02`, AP-09 | token previsível e papel no corpo | também token que ninguém verifica, alteração de conta alheia e fluxo público sobre conta existente |
| `03`, template | sem regra para a recomendação | a recomendação de CRITICAL/HIGH é o que a Fase 3 vai de fato fazer |

**Portão de fechamento da Fase 3** (novo no `SKILL.md`): antes de dizer que terminou, a skill monta uma linha para **cada** achado CRITICAL e HIGH, com a mudança que o resolve e a verificação executada com seu resultado. "Revisei o código" não vale para falha observável por requisição. Se algum ficar sem mudança ou sem verificação, o cabeçalho final é `PHASE 3: INCOMPLETE`. "Remaining findings" só aceita MEDIUM e LOW. A validação também passou a exigir testes negativos (401, 403, 410 e negação sem `ADMIN_TOKEN`).

### Agnosticismo de tecnologia

- Detecção por tabelas de sinais (manifesto, imports, registro de rotas) para vários ecossistemas, não só Python e Node.
- Catálogo descrito pelo comportamento ("consulta dentro de laço"), com a sintaxe como pista.
- Playbook com exemplos em Python e JavaScript sobre um domínio neutro (biblioteca), para o agente não copiar nomes de um projeto-alvo.
- Fase 3 com regra própria para projeto parcialmente organizado: manter o que está certo e mover só o que está na camada errada.
- As três cópias da skill são idênticas.

### Desafios

- **Projeto 3 já tem pastas:** auditar pela estrutura daria um falso "está bom". A Fase 2 manda olhar além das pastas e procurar código sem chamador.
- **Segurança contra contrato:** corrigir uma falha muda respostas e status. Resolvido pela regra de precedência acima, com o fluxo legítimo testado e cada mudança declarada.
- **Contaminação do teste:** este README contém a análise manual. A skill é instruída a analisar só o diretório atual e a não usar documentos de diretórios acima.
- **Permissões na sessão autora:** ela não podia usar o shell nem gravar em `.claude/`. A primeira versão da skill foi escrita em uma área de preparação fora do repositório e instalada nas três pastas em uma etapa posterior (commit `82eaa4b`).

---

## C) Resultados

Dados da **segunda rodada**: Claude Code (Sonnet), uma sessão nova por projeto, Fases 1–2, pausa na confirmação, revisão do relatório pelo coordenador (Claude Opus) e Fase 3 na mesma sessão com a resposta `y`. Há dois tipos de evidência:

- **Verificação independente:** um portão de segurança por projeto, escrito antes da segunda rodada, fora das sessões da skill. Ele sobe cada aplicação por HTTP numa cópia isolada, roda contra o código original e contra o refatorado, com e sem `ADMIN_TOKEN`. Os scripts não fazem parte deste repositório.
- **Declarado pela skill:** o que ela própria informou na saída das fases.

Commits: `cbb2e68` (projeto 1), `c60a5fb` (projeto 2), `34de373` (projeto 3) e `3fdc7ed` (relatórios).

### Resumo dos relatórios de auditoria

| Relatório | Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| [`audit-project-1.md`](reports/audit-project-1.md) | `code-smells-project` | 8 | 6 | 4 | 4 | 22 |
| [`audit-project-2.md`](reports/audit-project-2.md) | `ecommerce-api-legacy` | 3 | 8 | 3 | 5 | 19 |
| [`audit-project-3.md`](reports/audit-project-3.md) | `task-manager-api` | 4 | 2 | 6 | 4 | 16 |
| **Total** | | **15** | **16** | **13** | **13** | **57** |

- **Projeto 1:** injeção de SQL, SQL arbitrário e reset sem autenticação, senhas em texto puro e devolvidas pela API, `SECRET_KEY` no `/health`, depurador em `0.0.0.0`, god files, autenticação ausente e estoque inconsistente. Nenhuma API deprecated encontrada.
- **Projeto 2:** segredos no código, god class `AppManager`, hash de senha caseiro, entrada que derruba o processo, rotas administrativas abertas, checkout sobre conta alheia, cartão e chave no log e checkout sem transação. Sem API deprecated no código-fonte; há pacotes transitivos marcados no lockfile.
- **Projeto 3:** segredos no código, MD5 sem salt, hash devolvido nas respostas, depurador exposto, autenticação falsa, regra de negócio nas rotas, `datetime.utcnow()` e `Query.get()`.

Cada relatório cobre pelo menos cinco itens da análise manual: no projeto 1, 1.1–1.5 aparecem em F-01, F-02 e F-04 a F-08; no projeto 2, 2.1–2.5 em F-01, F-02, F-03, F-05 e F-07; no projeto 3, 3.1–3.5 em F-01 a F-05.

### Fechamento dos CRITICAL e HIGH

As tabelas resumem o portão de fechamento impresso pela própria skill na Fase 3.

#### Projeto 1 — 14 de 14

| Achado | Mudança | Verificação executada |
|---|---|---|
| F-01 injeção de SQL | `models/{produto,usuario,pedido}_model.py` | injeção no login → 401; `UNION` na busca → 0 resultados; nome com apóstrofo → 201 |
| F-02 segredos | `config/settings.py:14`, `database.py:123` | busca textual pelos segredos antigos sem resultado; senha antiga do admin → 401 |
| F-03 god files | `routes/`, `controllers/`, `services/`, `models/` | arquivos antigos removidos; 33 requisições respondidas |
| F-04 SQL arbitrário e reset | `routes/sistema_routes.py:10-12`, `controllers/sistema_controller.py:42` | `DELETE` por `/admin/query` → 410 e usuários intactos; reset sem token → 401, usuário comum → 403 |
| F-05 senhas em texto puro | `models/usuario_model.py:31,39`, `database.py:127-137` | senhas no banco começam com `scrypt:`; senha antiga convertida continua válida |
| F-06 senhas na API | `models/usuario_model.py:7` | listagem e consulta sem `senha` |
| F-07 `SECRET_KEY` no `/health` | `controllers/sistema_controller.py:27` | corpo só com `status`, `database`, `counts`, `versao` |
| F-08 depurador | `config/settings.py:28`, `app.py:31` | boot com `Debug mode: off` |
| F-09 exceções e dados pessoais | `middlewares/error_handler.py:21` | erro forçado → mensagem genérica; log sem e-mail nem senha |
| F-10 regra fora da camada | `services/pedido_service.py:8`, `services/relatorio_service.py:14` | relatório idêntico ao original; pedidos e status passam |
| F-11 conexão global | `database.py:73` | busca por `global` e `check_same_thread` sem resultado |
| F-12 sem autenticação | `middlewares/auth.py:16-68` | 401 sem token e com assinatura trocada nas 11 rotas; 403 para usuário comum e para A sobre B |
| F-13 integridade | `services/pedido_service.py:20,44`, `database.py:86` | item repetido → 400; estoque intacto após falha; cancelar devolve uma vez |
| F-14 validação | `controllers/validacao.py:23,75` | quantidade negativa, zero ou texto, tipos errados, `nan` e JSON malformado → 400 |

#### Projeto 2 — 11 de 11

| Achado | Mudança | Verificação executada |
|---|---|---|
| F-01 segredos | `src/config/index.js:3-11` | literais antigos não aparecem em `src/` |
| F-02 god class | `src/app.js:19-31` | checkout executado pelo service, sem HTTP, no teste de rollback |
| F-03 senhas | `src/services/passwordService.js:8-20` | hash scrypt com salt; senha quase igual → 401; sem `pwd` → 400 |
| F-04 tipos derrubam o processo | `src/validators/requestValidators.js:17-31` | `card`/`pwd` numéricos, objeto, array e booleano → 400; servidor de pé |
| F-05 rotas admin abertas | `src/routes/index.js:8-9` | sem token, com token errado ou sem `ADMIN_TOKEN` → 401 |
| F-06 conta alheia no checkout | `src/services/checkoutService.js:12-17, 26-27` | senha errada → 401; senha certa → 200 |
| F-07 cartão e chave no log | `src/services/checkoutService.js:30` | log só com `**** 4444`, sem chave |
| F-08 sem transação | `src/services/checkoutService.js:35-49` | falha injetada no pagamento: contagens iguais antes e depois |
| F-09 sem integridade referencial | `src/database/schema.js`, `src/services/userService.js:9-16` | `DELETE` direto → `FOREIGN KEY constraint failed`; relatório sem `Unknown` |
| F-10 regra nas rotas | `src/services/checkoutService.js`, `reportService.js` | controllers só chamam o service; rotas passaram |
| F-11 estado global | `src/app.js:19-25` | `globalCache` sem ocorrências; teste injetou o próprio banco |

#### Projeto 3 — 6 de 6

| Achado | Mudança | Verificação executada |
|---|---|---|
| F-01 segredos | `config/settings.py`, `seed.py`; `notification_service.py` removido | literais antigos não encontrados; seed sem variáveis gerou senhas aleatórias |
| F-02 MD5 | `models/user.py`, mínimo de 8 em `models/constants.py` | hash começa com `scrypt:`/`pbkdf2:`; senha `1234` → 400 |
| F-03 hash nas respostas | `models/user.py` (`to_dict`) | sem senha nem hash em login, listagem, consulta e update |
| F-04 depurador | `app.py` | servidor real com `Debug mode: off` |
| F-05 autenticação e autorização | `middlewares/auth.py`, `routes/*`, posse nos controllers | 401 sem token, com assinatura trocada e com o token antigo nas 17 operações protegidas; 403 em 18 acessos alheios ou de admin |
| F-06 regra nas rotas | `services/`, `controllers/` | `request`, `jsonify` e `db` saíram de `routes/` e `models/` nesses usos |

### Estrutura antes e depois

"Antes" é o commit `6d1ce62`. As árvores omitem `.claude/skills/refactor-arch/` e arquivos não versionados.

#### Projeto 1 — `code-smells-project`

Antes:

```
code-smells-project/
├── README.md
├── app.py
├── controllers.py
├── database.py
├── models.py
└── requirements.txt
```

Depois:

```
code-smells-project/
├── .env.example
├── README.md
├── app.py                  # composition root
├── database.py
├── errors.py
├── requirements.txt
├── config/                 # __init__, settings
├── models/                 # __init__, pedido, produto, sistema, usuario
├── services/               # __init__, notificacao, pedido, relatorio, usuario
├── controllers/            # __init__, pedido, produto, relatorio, sistema, usuario, validacao
├── routes/                 # __init__, pedido, produto, relatorio, sistema, usuario
└── middlewares/            # __init__, auth, error_handler
```

#### Projeto 2 — `ecommerce-api-legacy`

Antes:

```
ecommerce-api-legacy/
├── README.md
├── api.http
├── package-lock.json
├── package.json
└── src/
    ├── AppManager.js
    ├── app.js
    └── utils.js
```

Depois:

```
ecommerce-api-legacy/
├── .env.example
├── .gitignore
├── README.md
├── api.http
├── package-lock.json
├── package.json
└── src/
    ├── app.js              # composition root
    ├── constants.js
    ├── errors.js
    ├── logger.js
    ├── config/             # index
    ├── database/           # connection, schema, seed
    ├── models/             # auditLog, course, enrollment, payment, user
    ├── services/           # checkout, password, payment, report, user
    ├── controllers/        # checkout, report, user
    ├── routes/             # index
    ├── middlewares/        # adminAuth, errorHandler
    └── validators/         # requestValidators
```

#### Projeto 3 — `task-manager-api`

Antes:

```
task-manager-api/
├── README.md
├── app.py
├── database.py
├── requirements.txt
├── seed.py
├── models/                 # __init__, category, task, user
├── routes/                 # __init__, report, task, user
├── services/               # __init__, notification_service
└── utils/                  # __init__, helpers
```

Depois:

```
task-manager-api/
├── .env.example
├── .gitignore
├── README.md
├── app.py                  # composition root: create_app()
├── database.py
├── errors.py
├── requirements.txt
├── seed.py
├── config/                 # __init__, settings
├── models/                 # __init__, category, constants, task, user
├── services/               # __init__, auth, category, report, task, user
├── controllers/            # __init__, category, report, task, user, validators
├── routes/                 # __init__, category, report, system, task, user
├── middlewares/            # __init__, auth, error_handler
└── utils/                  # __init__, clock
```

### Checklist de validação

Os itens marcados têm evidência; as ressalvas estão na própria linha.

#### Projeto 1 — `code-smells-project`

**Fase 1 — Análise**

- [x] Linguagem detectada corretamente — Python
- [x] Framework detectado corretamente — Flask 3.1.1
- [x] Domínio da aplicação descrito corretamente — API de e-commerce: produtos, usuários, pedidos, itens e relatório de vendas
- [x] Número de arquivos analisados condiz com a realidade — 4 arquivos, ~780 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem
- [x] Cada finding tem arquivo e linhas exatos — todos têm; a exatidão foi conferida só por amostragem contra `6d1ce62` (`app.py:7, 59-61`, `controllers.py:289`, `database.py:4-10`)
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 22
- [x] Detecção de APIs deprecated incluída (se aplicável) — nenhuma encontrada, com a lista do que foi procurado
- [x] Skill pausa e pede confirmação antes da Fase 3 — a saída termina em `Proceed with refactoring (Phase 3)? [y/n]`

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded) — `config/settings.py`; portão independente sem `SECRET_KEY` nem senha de seed no código
- [x] Models criados para abstrair dados — `models/`
- [x] Views/Routes separadas para visualização ou roteamento — `routes/`; API JSON, sem templates
- [x] Controllers concentram o fluxo da aplicação — a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/error_handler.py`
- [x] Entry point claro — `app.py`
- [x] Aplicação inicia sem erros — boot independente na porta 5101
- [x] Endpoints originais respondem corretamente — portão independente 62/62 e 3/3; `/admin/query` responde 410 de propósito e as rotas não públicas exigem token

#### Projeto 2 — `ecommerce-api-legacy`

**Fase 1 — Análise**

- [x] Linguagem detectada corretamente — JavaScript (Node.js)
- [x] Framework detectado corretamente — Express 4.22.1 (declarado `^4.18.2`)
- [x] Domínio da aplicação descrito corretamente — LMS com checkout de cursos
- [x] Número de arquivos analisados condiz com a realidade — 3 arquivos, ~180 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem
- [x] Cada finding tem arquivo e linhas exatos — todos têm; conferidos por amostragem (`AppManager.js:45, 80, 131`, `utils.js:2-5`)
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 19
- [x] Detecção de APIs deprecated incluída (se aplicável) — **com ressalva:** nenhuma no código-fonte; a tabela lista só pacotes transitivos do lockfile
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded) — `src/config/index.js`; portão independente sem chave de gateway nem senha de banco no código
- [x] Models criados para abstrair dados — `src/models/`
- [x] Views/Routes separadas para visualização ou roteamento — `src/routes/index.js`; API sem templates
- [x] Controllers concentram o fluxo da aplicação — a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/errorHandler.js`
- [x] Entry point claro — `src/app.js`
- [x] Aplicação inicia sem erros — boot independente na porta 5102; a skill não pôde testar a porta 3000, ocupada na máquina
- [x] Endpoints originais respondem corretamente — **com ressalva:** portão independente 20/21 e 3/3; a falha está no resíduo conhecido abaixo

#### Projeto 3 — `task-manager-api`

**Fase 1 — Análise**

- [x] Linguagem detectada corretamente — Python
- [x] Framework detectado corretamente — Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
- [x] Domínio da aplicação descrito corretamente — gerenciador de tarefas: usuários, tasks, categorias, login e relatórios
- [x] Número de arquivos analisados condiz com a realidade — 15 arquivos `.py` (contando os `__init__.py`), ~1158 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem
- [x] Cada finding tem arquivo e linhas exatos — todos têm; conferidos por amostragem (`app.py:13, 34`, `models/user.py:21, 27-32`)
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 16
- [x] Detecção de APIs deprecated incluída (se aplicável) — `datetime.utcnow()`, `Query.get()` e `Model.query`, com equivalentes
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded) — `config/settings.py`; portão independente sem chave, credencial de SMTP ou senha de seed no código
- [x] Models criados para abstrair dados — `models/` já existia; ganhou `constants.py` e a serialização sem senha
- [x] Views/Routes separadas para visualização ou roteamento — `routes/`, com categorias separadas dos relatórios
- [x] Controllers concentram o fluxo da aplicação — `controllers/` novos; a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/error_handler.py`
- [x] Entry point claro — `app.py` com `create_app()`
- [x] Aplicação inicia sem erros — `seed.py` e boot independente na porta 5103
- [x] Endpoints originais respondem corretamente — portão independente 67/67 e 3/3; a skill declarou 44 chamadas nas 22 rotas pelo `test_client` do Flask

### Aplicações rodando após a refatoração

Trechos dos logs dos servidores durante o portão independente (linhas selecionadas):

```
# projeto 1
 * Debug mode: off
 * Running on http://127.0.0.1:5101
2026-12-22 18:14:49,546 INFO controllers.usuario_controller: Usuário 4 criado
2026-12-22 18:14:50,157 INFO werkzeug: 127.0.0.1 - - [22/Dec/2026 18:14:50] "POST /login HTTP/1.1" 401 -

# projeto 2
2026-12-22T21:15:10.504Z INFO LMS API rodando na porta 5102
2026-12-22T21:15:10.921Z INFO Pagamento PAID no cartão **** 4444
2026-12-22T21:15:11.237Z INFO Pagamento DENIED no cartão **** 4444

# projeto 3
 * Debug mode: off
 * Running on http://127.0.0.1:5103
2026-12-22 18:15:20,221 INFO services.task_service: Task criada: id=11
```

### Portão de segurança: antes e depois

| Projeto | Original, com `ADMIN_TOKEN` | Original, sem | Rodada 2, com `ADMIN_TOKEN` | Rodada 2, sem |
|---|---|---|---|---|
| 1 | 22/62 | 0/3 | **62/62** | **3/3** |
| 2 | 5/21 | 0/3 | **20/21** | **3/3** |
| 3 | 22/67 | 0/3 | **67/67** | **3/3** |

Antes (código original, trechos):

```
# projeto 1
FAIL [token] GET /usuarios sem token → 401 (obtido: 200 { "dados": [ { "criado_em": "2026-12-22 20:45:47", "email": "admin@loja.com", "id": 1, "nome": "Admin", "senha": "admin1)
FAIL [sql] nem o admin executa SQL (404/410) (obtido: 200 { "mensagem": "Query executada", "sucesso": true })
--- 22/62 PASS, 40 FAIL

# projeto 2
FAIL [posse] e-mail existente com senha errada é recusado (401/403) (obtido: 200 {"msg":"Sucesso","enrollment_id":3})
FAIL [token] exclusão sem token → 401 (obtido: 200 Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.)
FAIL [erro] cartão numérico → 400 (obtido: 000 )
--- 5/21 PASS, 16 FAIL

# projeto 3
FAIL [posse] A não troca a senha de B → 403 (obtido: 200 { "active": true, "created_at": "2026-12-22 20:46:06.823750", "email": "b14766255511@gate.dev", "id": 5, "name": "B", "p)
FAIL [token] token falso antigo → 401 (obtido: 200 [ { "active": true, "created_at": "2026-12-22 20:46:05.551612", "email": "joao@email.com", "id": 1, "name": "Jo\u00e3o S)
--- 22/67 PASS, 45 FAIL
```

Depois (rodada 2, trechos):

```
# projeto 1
PASS [token] GET /usuarios sem token → 401
PASS [posse] A não lê a conta de B → 403
PASS [sql] nem o admin executa SQL (404/410)
PASS [sql] nada foi gravado pelo SQL enviado
--- 62/62 PASS, 0 FAIL

# projeto 2
PASS [posse] e-mail existente com senha errada é recusado (401/403)
PASS [token] exclusão sem token → 401
FAIL [integridade] matrícula repetida não é cobrada de novo (obtido: 200 {"msg":"Sucesso","enrollment_id":5})
PASS [erro] cartão numérico → 400
--- 20/21 PASS, 1 FAIL

# projeto 3
PASS [posse] A não troca a senha de B → 403
PASS [posse] senha de B continua a mesma
PASS [token] token falso antigo → 401
--- 67/67 PASS, 0 FAIL
```

**Resíduo conhecido no projeto 2:** o mesmo aluno, com a senha certa, consegue se matricular outra vez no mesmo curso e é cobrado de novo. **Não está resolvido.** O item do portão nasceu de um achado do relatório da primeira rodada. O relatório da segunda não o aponta: o F-09 atual trata de chaves estrangeiras e e-mail `UNIQUE`, que foram implementados. Por isso não é um CRITICAL/HIGH da Fase 2 deixado aberto, mas é um defeito de integridade que continua na aplicação.

O portão não testa token expirado nem usuário desativado.

### Mudanças de comportamento intencionais

Declaradas pela skill. **Quem consome estas APIs precisa se adaptar:** rotas não públicas agora exigem token ou credencial de admin.

| Projeto | Mudanças |
|---|---|
| 1 | 401/403 sem credencial ou permissão; `/login` passa a devolver `token`; respostas sem `senha`; `/health` sem `secret_key`, `db_path`, `debug` e `ambiente`; erros internos com mensagem genérica; entrada inválida e e-mail duplicado → 400; status de pedido inexistente → 404; `/admin/query` → 410; pedido cancelado devolve o estoque e não muda mais de status; produto já vendido é desativado em vez de apagado; update valida como o create; `preco_max=0` filtra; CORS desligado sem `CORS_ORIGINS`; corpo limitado a 1 MB; debug desligado |
| 2 | relatório e exclusão exigem `X-Admin-Token`; checkout exige `pwd`, correta se o e-mail existe; formatos validados (e-mail, `c_id`, `card` de 13 a 19 dígitos, textos até 200); cartão recusado não cria usuário; **a exclusão apaga também matrículas e pagamentos do usuário, o que reduz a receita do relatório**; mensagem da exclusão mudou; `DELETE` → 404 para usuário inexistente e 400 para id inválido; relatório com ordem fixa; exige Node 20.17 |
| 3 | rotas não públicas exigem token e o usuário comum só vê o que é dele; token assinado, com expiração de 1 hora; `role` ignorado no cadastro anônimo; `role` e `active` só por admin; task sem `user_id` fica com quem a criou; senha mínima de 8; **senhas MD5 de bancos antigos deixam de funcionar**; CORS fechado; corpo acima de 1 MB → 413; tipos inválidos → 400; erro inesperado → `{"error": "Erro interno"}` |

### Remaining findings declarados pela skill

Nenhum CRITICAL ou HIGH.

| Projeto | Pendências |
|---|---|
| 1 | Nenhum do relatório. Fora dele, a skill apontou: o faturamento inclui pedidos cancelados; notificações sem provedor, só em log; login sem limite de tentativas |
| 2 | F-15 (LOW), parcial: `prebuild-install` 7.1.3 continua marcado como obsoleto, por ser dependência do `sqlite3` 6.0.1 |
| 3 | MEDIUM: login sem limite de tentativas; trocar a senha não invalida tokens já emitidos |

Some-se o resíduo do projeto 2 descrito acima. Os segredos e senhas antigos continuam no histórico do git e não devem ser reutilizados.

### Comportamento da skill em stacks diferentes

**Python/Flask concentrado em poucos arquivos (projeto 1).** A skill reconheceu "camadas nominais": `models.py` e `controllers.py` existiam, mas cada um acumulava quatro domínios. Separou por domínio, trocou a conexão global por uma por requisição e não alterou `requirements.txt`.

**Node.js/Express (projeto 2).** Mesmas três fases e mesmo formato de relatório, com camadas dentro de `src/` e a conexão injetada a partir de `app.js`. Sem tabela de usuários com papel, o admin é só o `ADMIN_TOKEN`. Senhas com `scrypt` da biblioteca padrão e `sqlite3` atualizado para `^6.0.1`. A skill registrou que atualizou o `api.http` sem executá-lo.

**Projeto parcialmente organizado (projeto 3).** A existência de `models/`, `routes/`, `services/` e `utils/` não foi tomada como boa arquitetura: a Fase 1 classificou como "MVC parcial". As camadas corretas foram mantidas, entraram `controllers/`, `config/` e `middlewares/`, a regra saiu das rotas e o código sem chamador foi removido, junto de três dependências sem uso.

**Em comum.** Houve chamadas negadas por falta de permissão nos três (4, 9 e 8, somando as duas etapas de cada projeto).

### Custo

`total_cost_usd` informado pelo Claude Code em cada chamada.

| Projeto | Chamada | `total_cost_usd` | Turnos |
|---|---|---|---|
| 1 | Fases 1–2 | 0,2560 | 12 |
| 1 | Fase 3 | 1,3766 | 59 |
| 2 | Fases 1–2 | 0,2200 | 11 |
| 2 | Fase 3 | 1,0577 | 74 |
| 3 | Fases 1–2 | 0,3290 | 24 |
| 3 | Fase 3 | 1,6351 | 84 |

A Fase 3 retoma a sessão das Fases 1–2 e o valor informado não permite saber se inclui o da chamada anterior; por isso não há soma.

---

## D) Como Executar

### Pré-requisitos

- Claude Code instalado e autenticado.
- Python 3 com `venv` e `pip`.
- Node.js 20.17 ou superior (exigência do projeto 2 refatorado) e `npm`.
- `curl` e portas livres.

### Ordem sugerida e comandos

Executar a partir da raiz do repositório, um projeto por vez. O argumento define onde o relatório é salvo.

```bash
cd code-smells-project
claude "/refactor-arch ../reports/audit-project-1.md"

cd ../ecommerce-api-legacy
claude "/refactor-arch ../reports/audit-project-2.md"

cd ../task-manager-api
claude "/refactor-arch ../reports/audit-project-3.md"
```

A skill imprime as Fases 1 e 2 e para. Revise o relatório e responda `y` para executar a Fase 3, ou `n` para encerrar sem alterações. Em modo não interativo, a confirmação é uma segunda chamada na mesma sessão:

```bash
claude -p "/refactor-arch ../reports/audit-project-1.md"
claude -c -p "y"
```

A Fase 3 precisa de permissão para editar arquivos e executar comandos. Na execução relatada na seção C, quem rodou foi o Claude Code com o modelo Sonnet, conduzido por um coordenador Claude Opus, com `--output-format json`, `--permission-mode acceptEdits` e uma lista em `--allowedTools` (leitura e edição, `python`, `pip`, `npm`, `node`, `curl` e utilitários de shell, entre outros). A segunda chamada repetiu as opções e retomou a sessão pelo identificador, com `claude -p --resume <id-da-sessão> ... "y"`.

O código deste repositório já está refatorado. Para repetir a auditoria sobre o original, parta do commit `6d1ce62` e copie a pasta `.claude/skills/refactor-arch/` atual para cada projeto.

### Como validar a refatoração

A Fase 3 valida boot e rotas e imprime a comparação antes/depois. Para conferir à mão, suba um projeto por vez (cada bloco parte da raiz) e rode os `curl` em outro terminal. As senhas e o token abaixo são exemplos descartáveis.

**Projeto 1** (porta 5000). As senhas de seed só valem quando o banco é criado: apague um `loja.db` anterior.

```bash
cd code-smells-project
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
SEED_ADMIN_PASSWORD='admin-exemplo-123' SEED_USER_PASSWORD='cliente-exemplo-123' .venv/bin/python app.py
```

```bash
curl -i http://localhost:5000/health                  # 200
curl -i http://localhost:5000/usuarios                # 401
curl -s -X POST http://localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"admin@loja.com","senha":"admin-exemplo-123"}'       # devolve "token"
curl -i http://localhost:5000/usuarios -H 'Authorization: Bearer <token>'   # 200
curl -i -X POST http://localhost:5000/admin/query     # 410
```

**Projeto 2** (porta 3000):

```bash
cd ecommerce-api-legacy
npm install
ADMIN_TOKEN='token-exemplo' npm start
```

```bash
curl -i http://localhost:3000/api/admin/financial-report                                  # 401
curl -i http://localhost:3000/api/admin/financial-report -H 'X-Admin-Token: token-exemplo' # 200
curl -i -X POST http://localhost:3000/api/checkout -H 'Content-Type: application/json' \
  -d '{"usr":"Teste","eml":"teste@exemplo.com","pwd":"senha-exemplo","c_id":1,"card":"4111222233334444"}'  # 200
```

**Projeto 3** (porta 5000). `seed.py` apaga e repopula o banco.

```bash
cd task-manager-api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export SEED_ADMIN_PASSWORD='admin-exemplo-123' SEED_USER_PASSWORD='usuario-exemplo-123'
.venv/bin/python seed.py && .venv/bin/python app.py
```

```bash
curl -i http://localhost:5000/health                  # 200
curl -i http://localhost:5000/tasks                   # 401
curl -s -X POST http://localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"joao@email.com","password":"admin-exemplo-123"}'    # devolve "token"
curl -i http://localhost:5000/users -H 'Authorization: Bearer <token>'      # 200
```

Os detalhes de configuração estão no `README.md` e no `.env.example` de cada projeto:

- **Senhas de seed:** `SEED_ADMIN_PASSWORD` e `SEED_USER_PASSWORD` nos projetos 1 e 3; `SEED_USER_PASSWORD` no projeto 2. Sem elas, as contas recebem senhas aleatórias.
- **Admin:** `ADMIN_TOKEN` habilita o cabeçalho `X-Admin-Token`; sem ele o cabeçalho não vale. Nos projetos 1 e 3, o token de um usuário admin também dá acesso.
- **Porta:** `PORT` altera a porta nos três projetos.
- **Variáveis:** as aplicações não carregam o `.env` sozinhas; exporte-as no shell.
