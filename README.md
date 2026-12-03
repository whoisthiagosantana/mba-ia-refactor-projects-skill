# Skill `refactor-arch` — auditoria e refatoração arquitetural automatizada

Entrega do desafio "Criação de Skills" sobre o repositório base `devfullcycle/mba-ia-refactor-projects-skill`.

Ferramenta: **Claude Code**. O Claude Code (Sonnet) fez a análise manual e escreveu a skill. A execução foi feita depois, também com o Claude Code (Sonnet), em modo não interativo, com uma sessão nova por projeto e sem o contexto de quem a escreveu. A confirmação da Fase 2 e a revisão dos relatórios ficaram com quem coordenou a execução.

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
├── SKILL.md                              # fluxo das 3 fases, regras e formatos de saída
└── references/
    ├── 01-project-analysis.md            # detecção de stack, banco, arquitetura, inventário de rotas
    ├── 02-anti-patterns-catalog.md       # 20 anti-patterns com sinais, severidade e APIs deprecated
    ├── 03-audit-report-template.md       # formato do relatório e pergunta de confirmação
    ├── 04-mvc-architecture.md            # camadas, dependências, contrato público
    └── 05-refactoring-playbook.md        # 16 transformações com antes/depois
```

- **`SKILL.md` contém o processo; as referências contêm o conhecimento.** Cada referência é lida só na fase que a usa.
- **Parada da Fase 2 explícita:** o turno termina depois da pergunta, inclusive em sessão não interativa. As Fases 1 e 2 são somente leitura; o relatório só é salvo em arquivo depois da confirmação.
- **Linha de base antes de refatorar:** a Fase 3 sobe o código original, chama todas as rotas e compara depois. Sem isso, "continua funcionando" não é verificável.
- **Contrato público preservado:** rotas, campos e status não mudam. Exceções são correções de segurança ou de erro, listadas em "Intentional behaviour changes".
- **Superfícies perigosas não são apagadas:** a rota continua registrada, desligada por padrão e habilitada por variável de ambiente e token.
- **Caminho do relatório como argumento** (`/refactor-arch <caminho>`), para a skill não carregar nomes específicos deste desafio.

### Anti-patterns incluídos e por quê

| Severidade | Itens | Motivo |
|---|---|---|
| CRITICAL (5) | injeção; segredo no código; god class; superfície perigosa exposta; senha insegura | Comprometem dados ou anulam a separação de responsabilidades |
| HIGH (5) | exposição de dado sensível; regra no controller; estado global; autenticação falsa ou ausente; integridade quebrada | Violam MVC/SOLID ou corrompem dados |
| MEDIUM (6) | N+1; duplicação; validação; tratamento de erros; **API deprecated**; configuração insegura | Padronização e desempenho |
| LOW (4) | magic numbers; nomes; `print` como log; código morto | Legibilidade |

Os itens saíram dos problemas da análise manual, generalizados em sinais de detecção que não citam nomes dos três projetos.

### Agnosticismo de tecnologia

- Detecção por tabelas de sinais (manifesto, imports, registro de rotas) para vários ecossistemas, não só Python e Node.
- Catálogo descrito pelo comportamento ("consulta dentro de laço"), com a sintaxe como pista.
- Playbook com exemplos em Python e JavaScript sobre um domínio neutro (biblioteca), para o agente não copiar nomes de um projeto-alvo.
- Fase 3 com regra própria para projeto parcialmente organizado: manter o que está certo e mover só o que está na camada errada.
- As três cópias da skill são idênticas.

### Desafios

- **Projeto 3 já tem pastas:** auditar pela estrutura daria um falso "está bom". A Fase 2 manda olhar além das pastas e procurar código sem chamador.
- **Segurança contra contrato:** corrigir vazamento muda respostas, e remover a rota de SQL quebraria o inventário. Resolvido com as regras de contrato de `04-mvc-architecture.md`.
- **Contaminação do teste:** este README contém a análise manual. A skill é instruída a analisar só o diretório atual e a não usar documentos de diretórios acima.
- **Permissões na sessão autora:** ela não podia usar o shell nem gravar em `.claude/`. A skill foi escrita em uma área de preparação fora do repositório e instalada nas três pastas em uma etapa posterior (commit `82eaa4b`). A sessão autora não testou a skill; o primeiro teste foi a execução descrita na seção C.
- **Iterações:** houve uma execução por projeto, sem ajuste nos arquivos de referência entre elas.

---

## C) Resultados

Cada projeto teve uma execução: Fases 1 e 2 em uma sessão nova, pausa na confirmação, revisão do relatório e Fase 3 na mesma sessão com a resposta `y`. Há dois tipos de evidência nesta seção:

- **Verificação independente:** as mesmas chamadas `curl` feitas contra o código original e contra o refatorado, fora das sessões da skill.
- **Declarado pela skill:** o que ela própria informou na saída das fases.

### Resumo dos relatórios de auditoria

| Relatório | Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| [`audit-project-1.md`](reports/audit-project-1.md) | `code-smells-project` | 8 | 5 | 4 | 4 | 21 |
| [`audit-project-2.md`](reports/audit-project-2.md) | `ecommerce-api-legacy` | 4 | 7 | 5 | 4 | 20 |
| [`audit-project-3.md`](reports/audit-project-3.md) | `task-manager-api` | 4 | 2 | 7 | 4 | 17 |
| **Total** | | **16** | **14** | **16** | **12** | **58** |

- **Projeto 1:** injeção de SQL, rotas de SQL arbitrário e reset abertas, senhas em texto puro e devolvidas pela API, `SECRET_KEY` exposta no `/health`, `debug=True` em `0.0.0.0` e god files. Nenhuma API deprecated encontrada.
- **Projeto 2:** segredos no código, hash de senha caseiro, god class `AppManager`, cartão e chave do gateway no log, checkout sem transação e entrada que derruba o processo. Em APIs deprecated, registrou o estilo de callbacks (sem deprecação formal) e pacotes transitivos marcados no lockfile.
- **Projeto 3:** MD5 sem salt, hash devolvido nas respostas, segredos no código, depurador exposto, autenticação falsa, regra de negócio nas rotas, `datetime.utcnow()` e `Query.get()`.

Cada relatório cobre pelo menos cinco itens da análise manual: 1.1–1.5 aparecem em F-01 a F-07 no projeto 1; 2.1–2.5 em F-01 a F-05 no projeto 2; 3.1–3.5 em F-01 a F-05 no projeto 3.

No projeto 1, a saída da Fase 3 cita o relatório pelo nome padrão da skill (`audit-code-smells-project.md`). No repositório ele está em `reports/audit-project-1.md`. A versão que entrou no commit `a0ee09f` tinha também um cabeçalho e a saída da Fase 1; o commit `fc10736` a substituiu pelo relatório gravado pela skill.

### Estrutura antes e depois

"Antes" é o commit `6d1ce62`. As árvores omitem `.claude/skills/refactor-arch/` e arquivos não versionados.

#### Projeto 1 — `code-smells-project` (commit `a0ee09f`)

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
├── .gitignore
├── README.md
├── app.py                  # composition root
├── database.py
├── errors.py
├── requirements.txt
├── config/                 # __init__, settings
├── models/                 # __init__, admin_model, pedido_model, produto_model, usuario_model
├── services/               # __init__, auth, notification, pedido, produto, relatorio
├── controllers/            # __init__, admin, pedido, produto, relatorio, sistema, usuario, validators
├── routes/                 # __init__, admin, pedido, produto, relatorio, sistema, usuario
└── middlewares/            # __init__, auth, error_handler
```

#### Projeto 2 — `ecommerce-api-legacy` (commit `4fe671d`)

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
    ├── errors.js
    ├── logger.js
    ├── config/             # index
    ├── database/           # connection, schema, seed
    ├── models/             # auditLog, course, enrollment, payment, paymentStatus, user
    ├── services/           # checkout, payment, report
    ├── controllers/        # checkout, report, user
    ├── routes/             # index
    ├── middlewares/        # adminAuth, asyncHandler, errorHandler
    ├── validators/         # requestValidators
    └── security/           # password
```

#### Projeto 3 — `task-manager-api` (commit `8cef74c`)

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
├── services/               # __init__, category, metrics, report, task, user, validators
├── controllers/            # __init__, category, report, system, task, user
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
- [x] Domínio da aplicação descrito corretamente — API de e-commerce: produtos, usuários, pedidos e relatório de vendas
- [x] Número de arquivos analisados condiz com a realidade — 4 arquivos, ~780 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem; sem APIs obsoletas, o aviso vem como linha da tabela
- [x] Cada finding tem arquivo e linhas exatos — todos têm; a exatidão foi conferida por amostragem contra `6d1ce62` (`app.py:7`, `app.py:88`, `controllers.py:289`, `database.py:4`), não linha a linha
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 21
- [x] Detecção de APIs deprecated incluída (se aplicável) — nenhuma encontrada, com a lista do que foi procurado
- [x] Skill pausa e pede confirmação antes da Fase 3 — a saída termina em `Proceed with refactoring (Phase 3)? [y/n]`

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC — `models/`, `controllers/`, `routes/`, mais `services/` e `middlewares/`
- [x] Configuração extraída para módulo de config (sem hardcoded) — `config/settings.py`; segredos e senhas de seed vêm do ambiente; porta, host e caminho do banco têm padrões
- [x] Models criados para abstrair dados — `models/`
- [x] Views/Routes separadas para visualização ou roteamento — `routes/`; a API responde JSON e não tem templates
- [x] Controllers concentram o fluxo da aplicação — `controllers/` tratam o HTTP; a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/error_handler.py`; o `/health` mantém tratamento próprio por ter formato de erro específico
- [x] Entry point claro — `app.py` com `create_app()`
- [x] Aplicação inicia sem erros — boot independente na porta 5101
- [x] Endpoints originais respondem corretamente — **com ressalva:** 24 de 26 chamadas com o mesmo status; as 2 rotas de `/admin` respondem 403 por padrão, de propósito. O modo habilitado não entrou na verificação independente

#### Projeto 2 — `ecommerce-api-legacy`

**Fase 1 — Análise**

- [x] Linguagem detectada corretamente — JavaScript (Node.js)
- [x] Framework detectado corretamente — Express 4.22.1 (manifesto original `^4.18.2`)
- [x] Domínio da aplicação descrito corretamente — LMS com checkout de cursos
- [x] Número de arquivos analisados condiz com a realidade — 3 arquivos, ~180 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem
- [x] Cada finding tem arquivo e linhas exatos — todos têm; a exatidão foi conferida por amostragem contra `6d1ce62` (`AppManager.js:28, 45, 46, 80, 131`; `utils.js:4`), não linha a linha
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 20
- [x] Detecção de APIs deprecated incluída (se aplicável) — **com ressalva:** nenhuma API deprecated do Node ou do Express em `src/`; F-15 cobre estilo legado e pacotes transitivos do lockfile
- [x] Skill pausa e pede confirmação antes da Fase 3 — a saída termina na mesma pergunta

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC — `src/models`, `src/controllers`, `src/routes`, mais `services/` e `middlewares/`
- [x] Configuração extraída para módulo de config (sem hardcoded) — `src/config/index.js`; chaves sem uso removidas, senha do seed vem do ambiente ou é aleatória
- [x] Models criados para abstrair dados — `src/models/`
- [x] Views/Routes separadas para visualização ou roteamento — `src/routes/index.js`; API sem templates
- [x] Controllers concentram o fluxo da aplicação — `src/controllers/`, com dependências injetadas em `app.js`; a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/errorHandler.js` e `asyncHandler.js`
- [x] Entry point claro — `src/app.js` (`createApp` e `start`)
- [x] Aplicação inicia sem erros — boot independente na porta 5102
- [x] Endpoints originais respondem corretamente — 7 de 7 chamadas com o mesmo status, cobrindo as 3 rotas. **Ressalva:** sem `ADMIN_TOKEN`; a proteção por token não foi testada

#### Projeto 3 — `task-manager-api`

**Fase 1 — Análise**

- [x] Linguagem detectada corretamente — Python
- [x] Framework detectado corretamente — Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
- [x] Domínio da aplicação descrito corretamente — gerenciador de tarefas: usuários, tasks, categorias, login e relatórios
- [x] Número de arquivos analisados condiz com a realidade — 12 arquivos `.py` com conteúdo (3 `__init__.py` vazios contados à parte), ~1158 linhas

**Fase 2 — Auditoria**

- [x] Relatório segue o template definido nos arquivos de referência — mesmas seções e ordem
- [x] Cada finding tem arquivo e linhas exatos — todos têm; as linhas de `utcnow` e `Query.get` foram conferidas com `git grep` em `6d1ce62`, os demais não foram conferidos linha a linha
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados — 17
- [x] Detecção de APIs deprecated incluída (se aplicável) — `datetime.utcnow()`, `Query.get()` e `Model.query`, com equivalentes
- [x] Skill pausa e pede confirmação antes da Fase 3 — a saída termina na mesma pergunta

**Fase 3 — Refatoração**

- [x] Estrutura de diretórios segue padrão MVC — `models/`, `controllers/`, `routes/`, mais `services/` e `middlewares/`
- [x] Configuração extraída para módulo de config (sem hardcoded) — `config/settings.py`; SMTP removido, senhas de seed por `SEED_PASSWORD` ou aleatórias
- [x] Models criados para abstrair dados — `models/` já existia; ganhou `constants.py` e a serialização sem senha
- [x] Views/Routes separadas para visualização ou roteamento — `routes/`, com categorias separadas dos relatórios
- [x] Controllers concentram o fluxo da aplicação — `controllers/` novos e finos; a regra de negócio fica em `services/`
- [x] Error handling centralizado — `middlewares/error_handler.py`
- [x] Entry point claro — `app.py` com `create_app()`; um servidor WSGI deve usar `app:create_app()`
- [x] Aplicação inicia sem erros — `seed.py` e boot independente na porta 5103
- [x] Endpoints originais respondem corretamente — 28 de 28 chamadas com o mesmo status, cobrindo as 22 rotas

### Aplicações rodando após a refatoração

Os trechos abaixo são da verificação independente, nas portas 5101, 5102 e 5103. O seed da versão refatorada recebeu as senhas antigas por variáveis `SEED_*`, para os logins dos `curl` coincidirem; sem isso, elas não valem em um banco novo. A comparação antes/depois é de **status HTTP**, não dos corpos campo a campo.

| Projeto | Chamadas | Mesmo status | Diferenças |
|---|---|---|---|
| 1 | 26 | 24 | `POST /admin/query` e `POST /admin/reset-db`: 200 → 403 (intencional) |
| 2 | 7 | 7 | nenhuma |
| 3 | 28 | 28 | nenhuma |

#### Projeto 1

Boot e requisições (trecho do log):

```
2026-12-03 08:55:08,643 WARNING config.settings: SECRET_KEY não definida: usando chave efêmera, tokens expiram ao reiniciar
2026-12-03 08:55:08,913 WARNING __main__: ADMIN_TOKEN não definido: rotas administrativas comuns estão abertas
2026-12-03 08:55:08,913 INFO __main__: Servidor iniciado em http://localhost:5101
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5101
2026-12-03 08:55:09,043 INFO controllers.produto_controller: Produto 11 criado
2026-12-03 08:55:09,044 INFO werkzeug: 127.0.0.1 - - [03/Dec/2026 08:55:09] "POST /produtos HTTP/1.1" 201 -
```

Respostas (o `/health` original também devolvia `secret_key`, `db_path`, `debug` e `ambiente`):

```
GET /health -> 200 | {"counts":{"pedidos":0,"produtos":10,"usuarios":3},"database":"connected","status":"ok","versao":"1.0.0"}
GET /usuarios/1 -> 200 | {"dados":{"criado_em":"2026-12-03 11:55:08","email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},"sucesso":true}
POST /pedidos -> 201 | {"dados":{"pedido_id":1,"total":89.9},"mensagem":"Pedido criado com sucesso","sucesso":true}
POST /admin/query -> 403 | {"erro":"Operação administrativa desabilitada","sucesso":false}
```

<details><summary>Status antes e depois (26 chamadas)</summary>

| # | Chamada | Antes | Depois |
|---|---|---|---|
| 1 | `GET /` | 200 | 200 |
| 2 | `GET /health` | 200 | 200 |
| 3 | `GET /produtos` | 200 | 200 |
| 4 | `GET /produtos/busca?q=Mouse&...` | 200 | 200 |
| 5 | `GET /produtos/1` | 200 | 200 |
| 6 | `GET /produtos/9999` | 404 | 404 |
| 7 | `POST /produtos` (válido) | 201 | 201 |
| 8 | `POST /produtos` (sem preço) | 400 | 400 |
| 9 | `PUT /produtos/11` | 200 | 200 |
| 10 | `DELETE /produtos/11` | 200 | 200 |
| 11 | `GET /usuarios` | 200 | 200 |
| 12 | `GET /usuarios/1` | 200 | 200 |
| 13 | `GET /usuarios/9999` | 404 | 404 |
| 14 | `POST /usuarios` | 201 | 201 |
| 15 | `POST /login` (válido) | 200 | 200 |
| 16 | `POST /login` (inválido) | 401 | 401 |
| 17 | `POST /pedidos` (válido) | 201 | 201 |
| 18 | `POST /pedidos` (produto inexistente) | 400 | 400 |
| 19 | `GET /pedidos` | 200 | 200 |
| 20 | `GET /pedidos/usuario/2` | 200 | 200 |
| 21 | `PUT /pedidos/1/status` (válido) | 200 | 200 |
| 22 | `PUT /pedidos/1/status` (inválido) | 400 | 400 |
| 23 | `GET /relatorios/vendas` | 200 | 200 |
| 24 | `POST /admin/query` | 200 | **403** |
| 25 | `POST /admin/reset-db` | 200 | **403** |
| 26 | `GET /health` | 200 | 200 |

</details>

#### Projeto 2

Log da aplicação (completo):

```
2026-12-03T12:01:55.951Z WARN ADMIN_TOKEN não definido: rotas administrativas estão abertas
2026-12-03T12:01:55.953Z INFO Frankenstein LMS rodando na porta 5102...
2026-12-03T12:01:56.384Z INFO Pagamento processado: cartão **** 4444, status PAID
2026-12-03T12:01:56.441Z INFO Pagamento processado: cartão **** 4444, status DENIED
```

Respostas:

```
POST /api/checkout -> 200 | {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout -> 400 | Pagamento recusado
GET /api/admin/financial-report -> 200 | [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":497,"students":[{"student":"Guilherme","paid":497}]}]
DELETE /api/users/1 -> 200 | Usuário deletado. O histórico de matrículas e pagamentos foi preservado sem dados pessoais.
```

| # | Chamada | Antes | Depois |
|---|---|---|---|
| 1 | `POST /api/checkout` (sucesso) | 200 | 200 |
| 2 | `POST /api/checkout` (pagamento recusado) | 400 | 400 |
| 3 | `POST /api/checkout` (`Bad Request`) | 400 | 400 |
| 4 | `POST /api/checkout` (curso não encontrado) | 404 | 404 |
| 5 | `GET /api/admin/financial-report` | 200 | 200 |
| 6 | `DELETE /api/users/1` | 200 | 200 |
| 7 | `GET /api/admin/financial-report` (após exclusão) | 200 | 200 |

#### Projeto 3

Seed, boot e requisições (trechos):

```
Seed concluído com sucesso!
  3 usuários
  4 categorias
  10 tasks

2026-12-03 09:10:11,297 WARNING app: ADMIN_TOKEN não definido: operações administrativas estão abertas
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5103
2026-12-03 09:10:11,698 INFO services.task_service: Task criada: id=11
2026-12-03 09:10:11,699 INFO werkzeug: 127.0.0.1 - - [03/Dec/2026 09:10:11] "POST /tasks HTTP/1.1" 201 -
```

Respostas (no original, `POST /users` devolvia o campo `password` e o token de login era `fake-jwt-token-1`):

```
GET /health -> 200 | {"status":"ok","timestamp":"2026-12-03 09:10:11.543367"}
GET /tasks/stats -> 200 | {"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10}
POST /users -> 201 | {"active":true,"created_at":"2026-12-03 12:10:12.010974","email":"curl@teste.dev","id":4,"name":"Curl","role":"user"}
POST /login -> 401 | {"error":"Credenciais inválidas"}
```

<details><summary>Status antes e depois (28 chamadas)</summary>

| # | Chamada | Antes | Depois |
|---|---|---|---|
| 1 | `GET /` | 200 | 200 |
| 2 | `GET /health` | 200 | 200 |
| 3 | `GET /tasks` | 200 | 200 |
| 4 | `GET /tasks/1` | 200 | 200 |
| 5 | `GET /tasks/9999` | 404 | 404 |
| 6 | `GET /tasks/search?q=bug&status=pending` | 200 | 200 |
| 7 | `GET /tasks/stats` | 200 | 200 |
| 8 | `POST /tasks` (válido) | 201 | 201 |
| 9 | `POST /tasks` (título curto) | 400 | 400 |
| 10 | `PUT /tasks/11` | 200 | 200 |
| 11 | `GET /users` | 200 | 200 |
| 12 | `GET /users/1` | 200 | 200 |
| 13 | `GET /users/9999` | 404 | 404 |
| 14 | `GET /users/1/tasks` | 200 | 200 |
| 15 | `POST /users` (válido) | 201 | 201 |
| 16 | `POST /users` (e-mail repetido) | 409 | 409 |
| 17 | `PUT /users/4` | 200 | 200 |
| 18 | `POST /login` (válido) | 200 | 200 |
| 19 | `POST /login` (inválido) | 401 | 401 |
| 20 | `GET /reports/summary` | 200 | 200 |
| 21 | `GET /reports/user/1` | 200 | 200 |
| 22 | `GET /categories` | 200 | 200 |
| 23 | `POST /categories` | 201 | 201 |
| 24 | `PUT /categories/5` | 200 | 200 |
| 25 | `DELETE /categories/5` | 200 | 200 |
| 26 | `DELETE /tasks/11` | 200 | 200 |
| 27 | `DELETE /users/4` | 200 | 200 |
| 28 | `GET /tasks/stats` | 200 | 200 |

</details>

### Comportamento da skill em stacks diferentes

**Python/Flask concentrado em poucos arquivos (projeto 1).** A skill reconheceu "camadas nominais": `models.py` e `controllers.py` existiam, mas cada um acumulava todos os domínios. Separou por domínio em `models/`, `services/`, `controllers/` e `routes/`, trocou a conexão global por uma por requisição (`flask.g`) e não alterou `requirements.txt`. Declarou 64 requisições comparadas com a própria linha de base e uma regressão encontrada e corrigida durante a validação (ID gigante na URL dando 500). Como o `git rm` não foi autorizado, removeu os arquivos antigos com `rm`.

**Node.js/Express (projeto 2).** As mesmas três fases e o mesmo formato de relatório foram usados, com as referências inalteradas. As adaptações ao ecossistema foram:

- camadas dentro de `src/`, com a conexão injetada a partir de `app.js`;
- callbacks aninhados convertidos em `async/await` sobre um wrapper de promises, com `asyncHandler` e middleware de erro do Express;
- hash de senha com `crypto.scrypt`, da biblioteca padrão;
- busca de APIs deprecated do Node e do Express, além de pacotes marcados no `package-lock.json`;
- `sqlite3` atualizado para `^6.0.1`, `engines` com Node 20.17 ou superior e `npm audit fix` sem `--force`, que também alterou o lockfile.

Foi a validação mais limitada: a skill informou que não testou `ADMIN_TOKEN`, `PORT`, `SEED_USER_PASSWORD`, `NODE_ENV=production` sem token nem `DB_PATH` em arquivo, e que não conseguiu guardar a linha de base em diretório temporário. A verificação independente rodou na porta 5102, mas também sem `ADMIN_TOKEN`: a proteção por token do projeto 2 segue **não testada em execução**.

**Projeto parcialmente organizado (projeto 3).** A existência de `models/`, `routes/`, `services/` e `utils/` não foi tomada como sinal de boa arquitetura: a Fase 1 classificou o projeto como "MVC parcial" e apontou que o service e os helpers não eram usados. Na Fase 3, as camadas corretas foram mantidas, entraram `controllers/`, `config/` e `middlewares/`, a regra das rotas foi para `services/`, as categorias ganharam rotas próprias e `notification_service.py` e `helpers.py`, sem uso, foram removidos. A skill também registrou os anti-patterns que **não** confirmou (AP-01, AP-03, AP-04, AP-08 e AP-10). Declarou 100 requisições nas duas versões, 76 idênticas e 24 com diferenças atribuídas a mudanças intencionais; a redução de N+1 não foi medida.

**Em comum.** As rotas foram preservadas e a autorização ficou incompleta, pela regra de contrato da skill: sem `ADMIN_TOKEN`, as rotas administrativas comuns continuam abertas nos três projetos. Houve comandos de shell negados por falta de permissão em todos (4, 6 e 3, somando as duas chamadas de cada projeto).

### Remaining findings declarados pela skill

| Projeto | Pendências |
|---|---|
| 1 | **AP-09:** sem `ADMIN_TOKEN` as rotas administrativas comuns ficam abertas; mesmo com ele, `GET /usuarios/<id>`, `GET /pedidos/usuario/<id>` e `POST /pedidos` não exigem autenticação. **AP-16:** CORS `*`, host `0.0.0.0` e servidor de desenvolvimento. **AP-10:** esquema sem chaves estrangeiras nem `UNIQUE`; dados antigos inconsistentes não são corrigidos. **AP-02/05:** bancos antigos mantêm as senhas fracas (com hash) e a chave antiga segue no histórico do git. **AP-11:** criação e cancelamento de pedido ainda consultam item a item. **AP-13:** sem política de senha nem limite para campos de usuário e descrição. **AP-19:** notificações continuam simuladas. **Dependências:** `werkzeug` e `itsdangerous` são importados, mas vêm só pelo Flask. |
| 2 | Rotas administrativas abertas sem `ADMIN_TOKEN` (AP-09); segredos no histórico do git; sem limite de tentativas no checkout, e o 401 revela que o e-mail existe; `prebuild-install` ainda deprecated e 2 vulnerabilidades (`qs` moderada, `tar` alta); sem testes automatizados. |
| 3 | **AP-09, o mais importante:** nenhuma rota verifica o token do login; qualquer pessoa cria, edita e apaga tasks e troca senha ou e-mail de qualquer conta, inclusive admin, mesmo com `ADMIN_TOKEN`. **AP-16:** CORS `*`, host `0.0.0.0` e servidor de desenvolvimento. **AP-05:** hashes MD5 antigos permanecem até o primeiro login; senha mínima de 4 caracteres. **AP-02:** segredos no histórico do git. |

Com essas pendências de autorização, as aplicações não estão prontas para exposição pública.

### Custo por projeto

Valores de `total_cost_usd` informados pelo Claude Code em cada chamada.

| Projeto | Chamada das Fases 1–2 | Chamada da Fase 3 | Soma das duas | Turnos (1–2 / 3) |
|---|---|---|---|---|
| 1 | US$ 0,28 | US$ 1,45 | US$ 1,73 | 12 / 74 |
| 2 | US$ 0,24 | US$ 1,20 | US$ 1,44 | 16 / 70 |
| 3 | US$ 0,33 | US$ 1,42 | US$ 1,75 | 24 / 59 |
| **Total** | **US$ 0,85** | **US$ 4,07** | **US$ 4,92** | |

**Como ler:** a Fase 3 retoma a mesma sessão, e o valor da segunda chamada aparenta ser acumulado: nos três casos, os tokens por modelo informados nela são a soma dos próprios com os da primeira, e o `total_cost_usd` corresponde a esse acumulado. Se for assim, a soma conta as Fases 1–2 duas vezes, e o custo efetivo é o da coluna "Chamada da Fase 3": **cerca de US$ 4,07 no total**.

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

A Fase 3 precisa de permissão para editar arquivos e executar comandos. Na execução relatada na seção C, as chamadas usaram o modelo Sonnet, `--output-format json`, `--permission-mode acceptEdits` e uma lista em `--allowedTools` (leitura e edição, `python`, `pip`, `npm`, `node`, `curl` e utilitários de shell, entre outros). A segunda chamada repetiu as opções e retomou a sessão pelo identificador, com `claude -p --resume <id-da-sessão> ... "y"`.

O código deste repositório já está refatorado. Para repetir a auditoria sobre o original, parta do commit `6d1ce62` e copie a pasta `.claude/skills/refactor-arch/` para cada projeto.

### Como validar a refatoração

A Fase 3 valida boot e rotas e imprime a comparação antes/depois. Para conferir de forma independente:

```bash
# Projeto 1 (porta padrão 5000)
cd code-smells-project
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python app.py
curl -i http://localhost:5000/health
curl -i http://localhost:5000/produtos

# Projeto 2 (porta padrão 3000)
cd ecommerce-api-legacy
npm install && npm start
curl -i http://localhost:3000/api/admin/financial-report
# demais requisições em api.http

# Projeto 3 (porta padrão 5000)
cd task-manager-api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python seed.py && .venv/bin/python app.py
curl -i http://localhost:5000/health
curl -i http://localhost:5000/tasks
```

Cada bloco parte da raiz do repositório; execute os `curl` em outro terminal. Os detalhes de configuração estão no `README.md` e no `.env.example` de cada projeto:

- **Senhas de seed:** as antigas não valem em um banco novo. Use `SEED_ADMIN_PASSWORD` e `SEED_CLIENT_PASSWORD` (projeto 1), `SEED_USER_PASSWORD` (projeto 2) ou `SEED_PASSWORD` (projeto 3).
- **Rotas administrativas:** `ADMIN_TOKEN` ativa a proteção; envie o cabeçalho `X-Admin-Token`. No projeto 1, `/admin/query` e `/admin/reset-db` respondem 403 até serem habilitadas também com `ENABLE_DANGEROUS_ADMIN`.
- **Porta:** `PORT` altera a porta nos três projetos.
