================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 4 | HIGH: 7 | MEDIUM: 5 | LOW: 4

## Findings

### [CRITICAL] Segredos e credenciais no código
ID: F-01 (AP-02)
File: src/utils.js:2-5; src/AppManager.js:18
Description: O objeto `config` traz em literal `dbUser` ("admin…"), `dbPass` ("senha_super…"), `paymentGatewayKey` ("pk_live_…") e `smtpUser`. O seed cria um usuário com senha literal de três dígitos.
Impact: Quem ler o repositório obtém uma chave de gateway com prefixo de produção e uma senha de banco; trocar qualquer um exige alterar código e fazer deploy.
Recommendation: Ler segredos de variáveis de ambiente, documentar em `.env.example`, tirar a senha fixa do seed e rotacionar os valores já publicados. (T-02)

### [CRITICAL] Armazenamento inseguro de senha
ID: F-02 (AP-05)
File: src/utils.js:17-23; src/AppManager.js:18, 68-69
Description: `badCrypto` repete 10000 vezes os 2 primeiros caracteres do base64 da senha e corta em 10, sem salt. O checkout usa a senha padrão "123456" quando `pwd` não vem, e o seed grava a senha em texto puro.
Impact: O "hash" depende apenas dos primeiros 12 bits da senha, então senhas diferentes colidem em massa. Contas criadas sem `pwd` ficam com senha conhecida.
Recommendation: Usar `crypto.scrypt` com salt aleatório, exigir senha na criação de conta e gravar o seed já com hash. (T-05)

### [CRITICAL] God class AppManager
ID: F-03 (AP-03)
File: src/AppManager.js:4-139
Description: `AppManager` abre o banco, cria o esquema, insere o seed, registra as rotas, executa SQL, aprova pagamento e monta o relatório, cobrindo usuários, cursos, matrículas, pagamentos e auditoria.
Impact: Nenhuma regra de checkout ou de relatório pode ser testada sem Express e SQLite; qualquer mudança passa pelo mesmo arquivo.
Recommendation: Separar em configuração, banco, models por entidade, services (checkout, relatório), controllers e rotas. (T-03)

### [CRITICAL] Número de cartão e chave do gateway em log
ID: F-04 (AP-06)
File: src/AppManager.js:45
Description: `console.log` imprime o cartão completo (`cc`) junto com `config.paymentGatewayKey`. Severidade elevada de HIGH para CRITICAL porque são o número integral do cartão e uma chave de produção, a cada checkout.
Impact: Quem lê os logs obtém cartões de clientes e a chave do gateway (violação de PCI DSS).
Recommendation: Remover a chave do log e mascarar o cartão, mantendo no máximo os 4 últimos dígitos. (T-06)

### [HIGH] Rotas administrativa e destrutiva sem autenticação
ID: F-05 (AP-09)
File: src/AppManager.js:80, 131-137
Description: `/api/admin/financial-report` e `DELETE /api/users/:id` não verificam credencial nem papel.
Impact: Qualquer pessoa na rede lê nomes de alunos e faturamento e apaga qualquer usuário.
Recommendation: Exigir um token administrativo vindo do ambiente, por middleware, nas duas rotas. (T-09)

### [HIGH] Checkout age sobre conta existente sem verificar senha
ID: F-06 (AP-09)
File: src/AppManager.js:40, 66, 73-74
Description: Quando o e-mail já existe, o handler usa o `user.id` encontrado e ignora `pwd` e `usr`.
Impact: Quem souber o e-mail de alguém cria matrículas e pagamentos na conta dessa pessoa.
Recommendation: Para e-mail existente, verificar a senha contra o hash antes de matricular e responder 401 se não conferir. (T-09)

### [HIGH] Checkout sem transação nem garantia de unicidade
ID: F-07 (AP-10)
File: src/AppManager.js:12, 14, 50-63, 69-72
Description: Usuário, matrícula, pagamento e log são gravados em escritas independentes, sem rollback. O usuário é inserido antes da decisão do pagamento. Não há `UNIQUE` em `users.email` nem em matrícula por usuário e curso.
Impact: Pagamento recusado deixa um usuário gravado; falha no insert de pagamento deixa matrícula sem cobrança; requisições repetidas ou concorrentes duplicam usuários e matrículas.
Recommendation: Decidir o pagamento antes de escrever, gravar tudo em uma transação com rollback e adicionar restrições de unicidade. (T-10)

### [HIGH] Exclusão de usuário deixa registros órfãos
ID: F-08 (AP-10)
File: src/AppManager.js:14-15, 131-137
Description: O `DELETE` remove só a linha de `users`; não há chaves estrangeiras. A própria resposta declara que matrículas e pagamentos "ficaram sujos no banco".
Impact: O relatório passa a listar alunos como "Unknown" e a somar receita de matrículas sem dono.
Recommendation: Definir chaves estrangeiras e tratar os dependentes em transação, sem perder o histórico financeiro sem decisão explícita. (T-10)

### [HIGH] Entrada sem validação de tipo derruba o processo
ID: F-09 (AP-13)
File: src/AppManager.js:29-35, 46, 68, 132; src/utils.js:19-21
Description: O checkout só testa se os campos são "truthy". `card` numérico faz `cc.startsWith` lançar `TypeError`, e `pwd` numérico faz `Buffer.from` lançar, ambos dentro de callbacks do sqlite3. E-mail, `c_id`, formato do cartão e `req.params.id` não são validados. Severidade elevada de MEDIUM para HIGH porque a exceção não é capturada.
Impact: Uma única requisição não autenticada encerra o servidor e, com o banco em memória, apaga todos os dados.
Recommendation: Validar presença, tipo e formato antes de qualquer consulta e responder 400. (T-13)

### [HIGH] Regra de negócio dentro das rotas
ID: F-10 (AP-07)
File: src/AppManager.js:28-78, 80-129
Description: Os handlers decidem a aprovação do pagamento (`cc.startsWith("4")`), criam usuário e matrícula, registram auditoria, atualizam cache e calculam a receita por curso, tudo junto com `req` e `res`.
Impact: As regras de pagamento e receita não são reutilizáveis nem testáveis sem HTTP.
Recommendation: Mover para services de checkout, pagamento e relatório; controllers apenas traduzem HTTP. (T-07)

### [HIGH] Estado global mutável e acoplamento sem injeção
ID: F-11 (AP-08)
File: src/utils.js:9-10, 12-15, 25; src/AppManager.js:7; src/app.js:8-10
Description: `globalCache` é um objeto de módulo mutado por `logAndCache` e exportado. `AppManager` instancia o próprio banco no construtor.
Impact: O cache cresce a cada usuário sem expiração, e não há como injetar um banco de teste.
Recommendation: Remover o cache sem leitor e injetar a conexão a partir do composition root. (T-08)

### [MEDIUM] Consultas N+1 no relatório financeiro
ID: F-12 (AP-11)
File: src/AppManager.js:83-127
Description: Uma consulta de cursos, uma de matrículas por curso e duas (usuário e pagamento) por matrícula, coordenadas pelos contadores `coursesPending` e `enrPending`.
Impact: O número de consultas cresce com as matrículas, e a ordem de cursos e alunos no JSON depende de qual callback termina primeiro.
Recommendation: Uma consulta com `LEFT JOIN` e ordenação explícita, agregando em um único passo. (T-11)

### [MEDIUM] Erros ignorados e sem tratamento central
ID: F-13 (AP-14)
File: src/AppManager.js:11-22, 38, 41, 51, 55, 57, 70, 84, 92, 104, 106, 133-135; src/app.js:5-14
Description: Erros de `initDb`, do log de auditoria e das consultas do relatório são ignorados. Erro de banco na busca do curso vira 404. O `DELETE` responde sucesso mesmo com erro ou id inexistente. Não há middleware de erro.
Impact: Uma falha em `enrollments` no relatório quebra em `enrollments.length` e derruba o processo; JSON malformado cai na página de erro padrão do Express, com stack trace fora de produção.
Recommendation: Promisificar o acesso ao banco, usar erros tipados e um middleware central; responder 404 para recurso inexistente. (T-14)

### [MEDIUM] Duplicação no controle de conclusão do relatório e nas respostas de erro
ID: F-14 (AP-12)
File: src/AppManager.js:96-99, 119-122; 41, 51, 55, 70, 84
Description: O bloco `report.push` / `coursesPending--` / `res.json` aparece duas vezes, e cada callback repete sua própria resposta 500.
Impact: Mudar o fechamento do relatório ou o formato de erro exige editar vários pontos.
Recommendation: Eliminar os contadores com a consulta única e centralizar a resposta de erro. (T-12)

### [MEDIUM] Estilo obsoleto de callbacks e pacotes transitivos deprecated
ID: F-15 (AP-15)
File: src/AppManager.js:37-77, 83-128; package-lock.json:37, 164, 767, 831, 1078, 1482, 1573, 1722, 2117
Description: Callbacks aninhados em até seis níveis, com `self` e `this` misturados (estilo legado, não é deprecação formal). O lockfile marca como deprecated `@npmcli/move-file`, `are-we-there-yet`, `gauge`, `glob`, `inflight`, `npmlog`, `prebuild-install`, `rimraf` e `tar`, nenhum deles dependência direta.
Impact: O fluxo é difícil de seguir e favorece erros ignorados; `glob` e `tar` antigos trazem aviso de vulnerabilidades no próprio lockfile.
Recommendation: Usar `async/await` sobre um wrapper de promises e avaliar a atualização de `sqlite3`, que traz os pacotes transitivos. (T-15)

### [MEDIUM] Configuração de runtime fixa no código
ID: F-16 (AP-16)
File: src/utils.js:6; src/app.js:6, 12; src/AppManager.js:7
Description: Porta e caminho do banco são literais, nada é lido do ambiente e não há configuração de ambiente de execução (`NODE_ENV`).
Impact: Mudar porta ou banco exige editar código, e erros de parsing expõem detalhes internos fora de produção.
Recommendation: Centralizar a configuração com leitura do ambiente (`PORT`, banco, ambiente) e tratar erros sem expor stack. (T-02, T-14)

### [LOW] Magic numbers e strings
ID: F-17 (AP-17)
File: src/AppManager.js:46, 48, 68, 108; src/utils.js:19-22
Description: Prefixo "4" de aprovação, status "PAID"/"DENIED", senha padrão e os números 10000, 2 e 10 aparecem soltos na lógica.
Impact: A regra de aprovação e os status ficam implícitos e podem divergir entre checkout e relatório.
Recommendation: Extrair constantes nomeadas para status e regra do gateway simulado. (T-16)

### [LOW] Nomes ruins
ID: F-18 (AP-18)
File: src/AppManager.js:4, 26, 29-33, 52, 132; src/utils.js:12, 17
Description: Variáveis `u`, `e`, `p`, `cid`, `cc`, `enrId`, alias `self`, classe `AppManager` e função `badCrypto`.
Impact: A leitura do checkout exige decifrar cada variável.
Recommendation: Nomear pelo domínio, mantendo os campos públicos `usr`, `eml`, `pwd`, `c_id`, `card`. (T-16)

### [LOW] console.log como log
ID: F-19 (AP-19)
File: src/utils.js:13; src/AppManager.js:45; src/app.js:13
Description: Eventos de cache, pagamento e inicialização saem direto no console; erros não são registrados.
Impact: Não há níveis nem registro de falhas para diagnóstico.
Recommendation: Usar um logger único com níveis e sem dados sensíveis. (T-16)

### [LOW] Código morto e configuração sem uso
ID: F-20 (AP-20)
File: src/utils.js:2-3, 5, 9-10, 14, 25; src/AppManager.js:2
Description: `totalRevenue` é importado e nunca usado; `globalCache` é exportado e escrito, mas nunca lido; `dbUser`, `dbPass` e `smtpUser` não têm leitor (confirmado por busca em `src/`).
Impact: Sugere integrações e um cache que não existem, e mantém segredos sem necessidade.
Recommendation: Remover o que não tem chamador. (T-16)

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| Callbacks aninhados (estilo legado, sem deprecação formal) | src/AppManager.js:37-77, 83-128 | `async/await` sobre wrapper de promises | F-15 |
| Pacotes transitivos marcados `deprecated` no lockfile | package-lock.json:37, 164, 767, 831, 1078, 1482, 1573, 1722, 2117 | Atualizar a dependência direta que os traz (`sqlite3`), compatibilidade a confirmar | F-15 |

Nenhuma API deprecated do Node ou do Express encontrada em `src/`. Verificado: `new Buffer`, `url.parse`, `querystring`, `createCipher`, `fs.exists`, `util._extend`, `util.isArray`, `body-parser`, `app.del`, `req.param`, `substr`. Avisos de runtime (`node --trace-deprecation`) não verificados na Fase 2, porque a aplicação não é executada nessa fase.

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
| POST | /api/checkout | src/AppManager.js:28 |
| GET | /api/admin/financial-report | src/AppManager.js:80 |
| DELETE | /api/users/:id | src/AppManager.js:131 |

================================
Total: 20 findings
================================
