# Catálogo de anti-patterns (Fase 2)

## Escala de severidade

| Severidade | Critério |
|---|---|
| CRITICAL | Falha grave de segurança ou arquitetura: impede o funcionamento correto, expõe dados sensíveis ou anula a separação de responsabilidades |
| HIGH | Forte violação de MVC/SOLID que dificulta muito manutenção e testes, ou risco sério de integridade |
| MEDIUM | Padronização, duplicação, desempenho moderado, validação ausente, middleware mal usado |
| LOW | Legibilidade, nomes, magic numbers, limpeza |

A severidade da entrada é o padrão. Ajuste um nível apenas com justificativa escrita no achado (ex.: segredo que protege só ambiente de teste).

## Como aplicar

Percorra AP-01 a AP-20 em ordem. Um achado por causa raiz: várias ocorrências do mesmo problema viram um achado com todos os intervalos de linha. Problemas distintos no mesmo trecho são achados distintos. Os sinais abaixo são pistas; confirme lendo o fluxo antes de relatar.

---

## CRITICAL

### AP-01 — Injeção (SQL, comando, template)
- **Severidade:** CRITICAL
- **Sinais:** consulta montada com `+`, f-string, `%`, `.format()` ou template literal contendo valor vindo de requisição; `exec`, `eval`, `os.system`, `shell=True` com entrada externa.
- **Busca:** `execute(`, `query(`, `raw(`, `text(` próximos de `+`, `f"`, `` `${ ``.
- **Impacto:** leitura, alteração ou destruição de dados; bypass de login.
- **Correção:** T-01.

### AP-02 — Segredo ou credencial no código
- **Severidade:** CRITICAL
- **Sinais:** literais em `SECRET_KEY`, `password`, `senha`, `pass`, `token`, `api_key`, chaves `pk_live`/`sk_`, senha de SMTP ou banco; credenciais de seed usadas como conta real.
- **Impacto:** vazamento pelo repositório; rotação exige deploy.
- **Correção:** T-02.

### AP-03 — God class / god file
- **Severidade:** CRITICAL
- **Sinais:** um arquivo ou classe que reúne persistência, roteamento e regra de negócio; um módulo atendendo 3 ou mais domínios; classe com nome genérico (`Manager`, `Utils`, `Helper`) no centro de tudo.
- **Impacto:** impossível testar em isolamento; toda mudança afeta tudo.
- **Correção:** T-03.

### AP-04 — Superfície perigosa exposta
- **Severidade:** CRITICAL
- **Sinais:** rota que executa SQL, código ou comando recebido na requisição; rota que apaga ou reseta a base sem autenticação.
- **Impacto:** controle total dos dados por qualquer pessoa na rede.
- **Correção:** T-04.

### AP-05 — Armazenamento inseguro de senha
- **Severidade:** CRITICAL
- **Sinais:** senha em texto puro no insert ou comparada na consulta; `md5`/`sha1` sem salt; "criptografia" caseira (base64, laço de concatenação, truncamento); senha padrão quando o campo falta.
- **Impacto:** um vazamento da base entrega as contas; colisões permitem acesso indevido.
- **Correção:** T-05.

## HIGH

### AP-06 — Exposição de dado sensível
- **Severidade:** HIGH
- **Sinais:** resposta que serializa senha ou hash; health/debug devolvendo segredo, caminho de banco ou configuração; número de cartão, senha ou chave em log; `str(exception)` devolvido ao cliente.
- **Impacto:** vazamento direto para clientes e para quem lê logs. Quando a resposta entrega segredo ou senha a qualquer chamador, eleve para CRITICAL.
- **Correção:** T-06.

### AP-07 — Regra de negócio no controller ou na rota
- **Severidade:** HIGH
- **Sinais:** handler longo com cálculo de total, desconto, aprovação de pagamento, transição de status, relatório ou efeitos colaterais (e-mail, push) misturados com `request`/`response`; regra de negócio escondida na camada de dados.
- **Impacto:** regra não reutilizável nem testável sem HTTP.
- **Correção:** T-07.

### AP-08 — Estado global mutável e acoplamento sem injeção
- **Severidade:** HIGH
- **Sinais:** `global`, conexão ou cache em variável de módulo mutada por funções; objetos exportados mutáveis; classe que instancia o próprio banco no construtor; conexão compartilhada entre threads (`check_same_thread=False`).
- **Impacto:** condição de corrida, vazamento de memória, testes que interferem entre si.
- **Correção:** T-08.

### AP-09 — Autenticação ou autorização ausente ou falsa
- **Severidade:** HIGH
- **Sinais:** token previsível (`'fake-token-' + id`), login que não gera credencial verificável; rota administrativa ou de escrita sensível sem verificação; papel (`role`, `tipo`) aceito do corpo da requisição; token emitido que nenhuma rota verifica; rota que troca senha, papel ou dado de um usuário sem conferir que o chamador é o dono ou admin; fluxo público que age sobre conta existente sem conferir a senha.
- **Impacto:** qualquer um age como qualquer um; escalada de privilégio.
- **Correção:** T-09.

### AP-10 — Integridade de dados quebrada
- **Severidade:** HIGH
- **Sinais:** várias escritas relacionadas sem transação (e sem rollback no erro); exclusão do pai deixando filhos órfãos; checagem de estoque ou saldo separada da baixa; erro de escrita ignorado no callback.
- **Impacto:** dados inconsistentes, venda sem estoque, cobrança sem registro.
- **Correção:** T-10.

## MEDIUM

### AP-11 — Consulta N+1 e agregação na aplicação
- **Severidade:** MEDIUM
- **Sinais:** consulta dentro de `for`/`forEach`/`map`; acesso a relação lazy dentro de laço (inclusive `len(obj.relacao)`); várias contagens em sequência que um `GROUP BY` resolve; carregar a tabela inteira para contar ou filtrar em memória.
- **Impacto:** latência cresce com o volume; em código assíncrono, ordem não determinística e contadores manuais.
- **Correção:** T-11.

### AP-12 — Duplicação de código
- **Severidade:** MEDIUM
- **Sinais:** mesmo bloco de serialização, validação, cálculo (ex.: "atrasado") ou mapeamento de linha repetido; método existente no model reimplementado nas rotas; listas de valores válidos repetidas.
- **Impacto:** correção aplicada em um lugar e esquecida nos outros.
- **Correção:** T-12.

### AP-13 — Validação de entrada ausente ou incompleta
- **Severidade:** MEDIUM
- **Sinais:** `request.get_json()`/`req.body` usado sem checar presença e tipo; `float()`/`int()` direto em query string; comparação numérica com valor que pode ser texto; update que valida menos que o create; quantidade negativa aceita; id referenciado sem verificar existência.
- **Impacto:** erro 500 onde caberia 400; dados inválidos persistidos.
- **Correção:** T-13.

### AP-14 — Tratamento de erros disperso ou engolido
- **Severidade:** MEDIUM
- **Sinais:** `try/except` repetido em todo handler; `except:` sem tipo; `err` de callback ignorado; resposta de sucesso quando nada foi alterado; ausência de handler central.
- **Impacto:** falhas invisíveis, respostas inconsistentes.
- **Correção:** T-14.

### AP-15 — API deprecated ou obsoleta
- **Severidade:** MEDIUM
- **Sinais:** ver a tabela abaixo.
- **Impacto:** avisos hoje, quebra na próxima atualização.
- **Correção:** T-15. Sempre informe o equivalente moderno.

| Ecossistema | Obsoleto | Equivalente moderno |
|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()`, `utcfromtimestamp()` | `datetime.now(timezone.utc)` (atenção à comparação naive x aware) |
| SQLAlchemy 2.x | `Model.query.get(id)`, `Query.get()` | `db.session.get(Model, id)` |
| SQLAlchemy 2.x | `Model.query...` (estilo legado) | `db.session.execute(db.select(Model)...)` |
| Flask ≥ 2.3 | `before_first_request`, `FLASK_ENV`, `flask.json.JSONEncoder` | inicialização na factory, `--debug`/`FLASK_DEBUG`, `app.json` provider |
| Python | `imp`, `distutils`, `asyncio.get_event_loop()` fora de loop | `importlib`, `sysconfig`/`packaging`, `asyncio.run()` |
| Node | `new Buffer()` | `Buffer.from()` / `Buffer.alloc()` |
| Node | `url.parse()`, `querystring` | `new URL()`, `URLSearchParams` |
| Node | `crypto.createCipher` | `crypto.createCipheriv` |
| Node | `fs.exists`, `util._extend`, `util.isArray` | `fs.access`/`fs.stat`, `Object.assign`, `Array.isArray` |
| Express | `body-parser` separado, `app.del`, `req.param()`, `res.send(status)` | `express.json()`, `app.delete`, `req.params/body/query`, `res.sendStatus()` |
| JS | `String.prototype.substr` | `slice` / `substring` |
| Estilo legado (não é deprecação formal) | callbacks aninhados onde há API de promises | `async/await` |

Fontes de evidência complementares: campo `"deprecated"` no lockfile (pacotes obsoletos, em geral transitivos; diga se são diretos), avisos de `python -W default` e `node --trace-deprecation` quando a aplicação for executada na Fase 3, e a documentação da versão declarada. Só afirme deprecação que você reconhece com segurança para a versão do projeto; item incerto vai marcado como "a confirmar". Se nada for encontrado, escreva o que foi procurado.

### AP-16 — Configuração de runtime insegura ou middleware mal usado
- **Severidade:** MEDIUM
- **Sinais:** `debug=True` fixo (com `host=0.0.0.0` o depurador permite execução remota de código: eleve para CRITICAL); CORS liberado para qualquer origem; ausência de limite de corpo; ambiente e porta fixos no código.
- **Impacto:** depurador exposto, acesso indevido por navegador.
- **Correção:** T-02 e T-14.

## LOW

### AP-17 — Magic numbers e strings
- **Severidade:** LOW
- **Sinais:** limites, faixas de desconto, status, papéis, portas e prioridades como literais no meio da lógica.
- **Correção:** T-16.

### AP-18 — Nomes ruins
- **Severidade:** LOW
- **Sinais:** variáveis de uma ou duas letras com significado de domínio (`u`, `e`, `cc`), abreviações em campos, builtins sombreados (`id`, `type`, `list`), `cursor2`/`cursor3`, nome que mente sobre o que faz.
- **Correção:** T-16 (nomes de campos da API pública são contrato e não mudam).

### AP-19 — `print`/`console.log` como log
- **Severidade:** LOW
- **Sinais:** saída direta para eventos e erros; "envio" de e-mail simulado por print dentro do handler.
- **Correção:** T-16.

### AP-20 — Código morto e dependências sem uso
- **Severidade:** LOW
- **Sinais:** imports não usados; funções, services e constantes que ninguém chama; pacotes no manifesto sem import; exportação de variável sem leitor.
- **Correção:** T-16. Confirme com busca antes de afirmar que não há chamador.
