# Skill `refactor-arch` — auditoria e refatoração arquitetural automatizada

Entrega do desafio "Criação de Skills" sobre o repositório base `devfullcycle/mba-ia-refactor-projects-skill`.

Ferramenta: **Claude Code**. O Claude Code (Sonnet) fez a análise manual e escreveu a skill. A execução da skill é feita em uma sessão separada do Claude Code, sem o contexto de quem a escreveu.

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
- **Permissões na sessão autora:** ela não podia usar o shell nem gravar em `.claude/`. A skill foi escrita em uma área de preparação fora do repositório, para ser instalada nas três pastas por quem tivesse permissão. A autora não testou a skill.

---

## C) Resultados

Preenchida após a execução da skill.

---

## D) Como Executar

### Pré-requisitos

- Claude Code instalado e autenticado.
- Python 3 com `venv` e `pip`.
- Node.js e `npm`.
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

A Fase 3 precisa de permissão para editar arquivos e executar comandos.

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

Cada bloco parte da raiz do repositório; execute os `curl` em outro terminal. Se a refatoração protegeu rotas administrativas, a saída da Fase 3 informa as variáveis necessárias.
