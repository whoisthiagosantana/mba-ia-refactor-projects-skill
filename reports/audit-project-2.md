================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 3 | HIGH: 8 | MEDIUM: 3 | LOW: 5

## Findings

### [CRITICAL] Segredos e credenciais no código
ID: F-01 (AP-02)
File: src/utils.js:2-5; src/AppManager.js:18
Description: O objeto `config` traz literais `dbUser`, `dbPass` (`senh…`), `paymentGatewayKey` (`pk_l…`, chave live) e `smtpUser`. O seed cria um usuário com senha literal de três caracteres.
Impact: Quem lê o repositório obtém a chave do gateway e a senha de produção. Trocar qualquer uma exige deploy.
Recommendation: Ler a configuração de variáveis de ambiente, remover os literais, receber a senha de seed por ambiente e documentar em `.env.example`. Os valores já publicados no git precisam ser rotacionados pelo dono (T-02)

### [CRITICAL] God class
ID: F-02 (AP-03)
File: src/AppManager.js:4-139
Description: `AppManager` abre o banco, cria o esquema, insere o seed, registra as três rotas, executa o SQL e decide o pagamento.
Impact: Nenhuma regra pode ser testada sem subir HTTP e banco. Os cinco domínios mudam no mesmo arquivo.
Recommendation: Separar em config, models, services, controllers, rotas e middlewares (T-03)

### [CRITICAL] Armazenamento inseguro de senha
ID: F-03 (AP-05)
File: src/utils.js:17-23; src/AppManager.js:18, 68
Description: `badCrypto` repete os 2 primeiros caracteres do base64 e corta em 10, então o resultado depende só do primeiro byte e meio da senha. O seed grava a senha em texto puro. Sem `pwd`, o checkout usa a senha padrão `123456`.
Impact: Senhas com o mesmo início geram o mesmo "hash". Contas podem nascer com senha conhecida.
Recommendation: Usar `crypto.scrypt` com salt e comparação em tempo constante, inclusive no seed. Eliminar a senha padrão (T-05)

### [HIGH] Entrada sem validação de tipo derruba o processo
ID: F-04 (AP-13)
File: src/AppManager.js:29-35, 46, 68
Description: Só a presença dos campos é checada. `card` numérico faz `cc.startsWith` lançar dentro de callback do sqlite3. `pwd` numérico faz `Buffer.from` lançar. E-mail e `c_id` não têm formato validado. A queda foi deduzida da leitura e ainda não foi executada. Severidade elevada de MEDIUM para HIGH por isso.
Impact: Uma requisição anônima encerra o servidor e apaga o banco em memória.
Recommendation: Validar tipo e formato de todos os campos e responder 400 antes de qualquer acesso ao banco (T-13)

### [HIGH] Rotas administrativas sem autenticação
ID: F-05 (AP-09)
File: src/AppManager.js:80-129, 131-137
Description: O relatório financeiro e a exclusão de usuário não verificam nenhuma credencial.
Impact: Qualquer pessoa na rede lê receita e nomes de alunos e apaga usuários percorrendo os ids.
Recommendation: Exigir token de admin (`ADMIN_TOKEN`) nas duas rotas, negando quando a variável não estiver definida (T-09)

### [HIGH] Checkout age sobre conta existente sem conferir a senha
ID: F-06 (AP-09)
File: src/AppManager.js:40-41, 66-75
Description: Se o e-mail já existe, `processPaymentAndEnroll(user.id)` é chamado sem comparar `pwd`.
Impact: Quem souber o e-mail de um aluno cria matrículas e pagamentos na conta dele.
Recommendation: Para conta existente, exigir `pwd` e conferir o hash (401 se não bater). Para conta nova, `pwd` passa a ser obrigatória (T-09)

### [HIGH] Número de cartão e chave do gateway em log
ID: F-07 (AP-06)
File: src/AppManager.js:45
Description: `console.log` imprime o cartão completo e `config.paymentGatewayKey`.
Impact: Quem lê os logs obtém cartões de clientes e a chave live.
Recommendation: Remover a chave do log e registrar no máximo os 4 últimos dígitos do cartão (T-06)

### [HIGH] Checkout sem transação
ID: F-08 (AP-10)
File: src/AppManager.js:50-62, 69-72
Description: Usuário, matrícula, pagamento e auditoria são gravados em quatro comandos independentes, sem rollback.
Impact: Falha no pagamento deixa matrícula sem cobrança. Cartão recusado deixa o usuário novo criado.
Recommendation: Gravar tudo em uma única transação, com rollback em qualquer erro (T-10)

### [HIGH] Sem integridade referencial nem unicidade
ID: F-09 (AP-10)
File: src/AppManager.js:12-15, 40-72, 131-137
Description: As tabelas não têm chave estrangeira e `email` não é `UNIQUE`. A exclusão apaga só o usuário, e a própria resposta admite que matrículas e pagamentos ficam órfãos.
Impact: O relatório mostra alunos `Unknown`. Checkouts simultâneos com o mesmo e-mail criam contas duplicadas.
Recommendation: Declarar FKs com `PRAGMA foreign_keys`, e-mail `UNIQUE` e exclusão transacional dos dependentes (T-10)

### [HIGH] Regra de negócio dentro das rotas
ID: F-10 (AP-07)
File: src/AppManager.js:28-78, 80-129
Description: A aprovação do pagamento, a matrícula e o cálculo de receita estão nos handlers, junto de `req` e `res`.
Impact: A regra de pagamento não é reutilizável nem testável sem HTTP.
Recommendation: Extrair para services de checkout e relatório, com controllers finos (T-07)

### [HIGH] Estado global mutável e banco sem injeção
ID: F-11 (AP-08)
File: src/utils.js:9-15, 25; src/AppManager.js:7
Description: `globalCache` é um objeto de módulo exportado que cresce a cada checkout. `AppManager` instancia o próprio banco no construtor.
Impact: O consumo de memória cresce sem limite e não dá para injetar um banco de teste.
Recommendation: Remover o cache, que nunca é lido, e injetar a conexão a partir do composition root (T-08)

### [MEDIUM] N+1 no relatório financeiro
ID: F-12 (AP-11)
File: src/AppManager.js:83-127
Description: Faz uma consulta por curso e duas por matrícula, controlando o fim com contadores manuais repetidos em 96-99 e 119-121.
Impact: A latência cresce com as matrículas e a ordem de cursos e alunos não é determinística.
Recommendation: Usar uma consulta com `LEFT JOIN`, ordenada, e agregar em um único ponto (T-11)

### [MEDIUM] Erros ignorados e sem tratamento central
ID: F-13 (AP-14)
File: src/AppManager.js:38, 57, 92-93, 104, 106, 133-135; src/app.js:5-10
Description: O `err` é ignorado em auditoria, matrículas, usuário, pagamento e exclusão. Erro de banco na busca do curso vira 404. A exclusão responde sucesso mesmo sem apagar nada. Não há handler central.
Impact: Falhas ficam invisíveis. JSON malformado cai no handler padrão do Express, que devolve stack trace fora de produção.
Recommendation: Propagar erros para um middleware central e responder 404 quando o usuário não existir (T-14)

### [MEDIUM] Configuração de runtime fixa no código
ID: F-14 (AP-16)
File: src/utils.js:6; src/app.js:12
Description: A porta 3000 é um literal, sem leitura de `PORT` nem de ambiente.
Impact: Não é possível subir em outra porta ou ambiente sem editar o código.
Recommendation: Criar módulo de configuração que leia o ambiente, mantendo 3000 como padrão (T-02)

### [LOW] Dependências transitivas obsoletas
ID: F-15 (AP-15)
File: package.json:11; package-lock.json:1573, 2117
Description: O lockfile marca como `deprecated` pacotes puxados pelo `sqlite3`, entre eles `prebuild-install` e `tar@6`. Nenhum é dependência direta. Severidade reduzida para LOW porque o código não os chama.
Impact: Avisos na instalação e risco de falha em versões futuras do Node.
Recommendation: Atualizar o `sqlite3` se houver versão compatível que os remova, mantendo o mesmo banco (T-15)

### [LOW] Magic numbers e strings
ID: F-16 (AP-17)
File: src/AppManager.js:46, 48, 68, 108; src/utils.js:19-22
Description: O prefixo `"4"`, os status `PAID` e `DENIED`, a senha padrão e os limites de `badCrypto` são literais no meio da lógica.
Impact: A regra de aprovação fica escondida e sujeita a divergir.
Recommendation: Extrair constantes nomeadas (T-16)

### [LOW] Nomes ruins
ID: F-17 (AP-18)
File: src/AppManager.js:4, 29-33, 52
Description: `u`, `e`, `p`, `cid`, `cc`, `enrId` e a classe genérica `AppManager`.
Impact: A leitura do checkout exige decifrar cada variável.
Recommendation: Renomear as variáveis internas e manter os nomes dos campos da API (T-16)

### [LOW] console.log como log
ID: F-18 (AP-19)
File: src/AppManager.js:45; src/utils.js:13; src/app.js:13
Description: Eventos são escritos direto na saída, sem nível.
Impact: Não há como filtrar erro de informação.
Recommendation: Criar um logger simples com níveis (T-16)

### [LOW] Código morto
ID: F-19 (AP-20)
File: src/utils.js:2-3, 5, 10, 25; src/AppManager.js:2, 59
Description: `totalRevenue` é importado e nunca usado. `dbUser`, `dbPass` e `smtpUser` não têm leitor. O cache é escrito e nunca lido.
Impact: Sugere funcionalidades que não existem.
Recommendation: Remover (T-16)

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| prebuild-install 7.1.3 (transitiva) | package-lock.json:1573 | versão de sqlite3 sem essa dependência (a confirmar) | F-15 |
| tar 6.2.1 (transitiva) | package-lock.json:2117 | tar em versão suportada | F-15 |
| @npmcli/move-file, are-we-there-yet, gauge, glob 7, inflight, npmlog, rimraf 3 (transitivas opcionais) | package-lock.json:37, 164, 767, 831, 1078, 1482, 1722 | versões suportadas | F-15 |

No código-fonte não há API deprecated. Verificado: `new Buffer`, `url.parse`, `querystring`, `crypto.createCipher`, `fs.exists`, `util._extend`, `util.isArray`, `body-parser` separado, `app.del`, `req.param`, `res.send(status)` e `substr`. Os callbacks aninhados são estilo legado, não deprecação formal.

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
| POST | /api/checkout | src/AppManager.js:28 |
| GET | /api/admin/financial-report | src/AppManager.js:80 |
| DELETE | /api/users/:id | src/AppManager.js:131 |

================================
Total: 19 findings
================================
