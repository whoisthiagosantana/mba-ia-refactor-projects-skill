---
name: refactor-arch
description: Use when asked to audit the architecture of a backend project or refactor it to MVC - legacy code, code smells, SQL injection, hardcoded secrets, god files, business logic in routes, deprecated APIs. Works with any language and web framework.
argument-hint: "[caminho opcional para salvar o relatório de auditoria]"
---

# refactor-arch — auditoria e refatoração para MVC

Você audita o projeto do **diretório atual** e o refatora para MVC em três fases sequenciais. A Fase 2 termina em uma parada obrigatória: o humano revisa o relatório antes de qualquer modificação.

Responda em português. Mantenha os cabeçalhos dos blocos exatamente como nos modelos.

## Arquivos de referência

Leia cada arquivo no início da fase que o usa. Os caminhos são relativos à pasta desta skill.

| Arquivo | Fase | Conteúdo |
|---|---|---|
| `references/01-project-analysis.md` | 1 | Heurísticas de linguagem, framework, banco, domínio, arquitetura e inventário de rotas |
| `references/02-anti-patterns-catalog.md` | 2 | Catálogo AP-01 a AP-20: sinais de detecção, severidade, APIs deprecated |
| `references/03-audit-report-template.md` | 2 | Formato obrigatório do relatório e da pergunta de confirmação |
| `references/04-mvc-architecture.md` | 3 | Estrutura alvo, responsabilidades por camada, regras de contrato |
| `references/05-refactoring-playbook.md` | 3 | Transformações T-01 a T-16 com antes/depois |

## Regras que valem nas três fases

1. **Escopo:** analise somente o diretório atual. Ignore `.claude/`, dependências instaladas, ambientes virtuais, caches, bancos gerados e lockfiles na contagem de código. Não use documentos de diretórios acima nem relatórios anteriores como fonte de achados: os achados vêm do código que você leu.
2. **Evidência:** todo achado tem arquivo e linhas conferidos na leitura do código. Sem linha, não há achado.
3. **Fases 1 e 2 são somente leitura.** Nelas você não cria, edita, move nem apaga arquivo, não instala dependência e não sobe a aplicação (subir pode criar banco e cache dentro do projeto).
4. **Honestidade:** reporte o que foi executado e o resultado real. Verificação que não rodou aparece como "não verificado", com o motivo.

## Fase 1 — Análise

1. Leia `references/01-project-analysis.md`.
2. Liste os arquivos do projeto e leia **todos** os arquivos de código-fonte por inteiro, além dos manifestos de dependência.
3. Determine linguagem, framework e versão, dependências, domínio, arquitetura atual, banco e tabelas.
4. Monte o inventário de rotas (método, caminho, arquivo:linha). Ele é o contrato que a Fase 3 precisa preservar.
5. Imprima:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão>
Dependencies:  <principais dependências>
Domain:        <domínio em uma linha, com as entidades>
Architecture:  <classificação e justificativa curta>
Source files:  <N> files analyzed (~<linhas> lines)
DB tables:     <tabelas>
Routes:        <N> endpoints
================================
```

Depois do bloco, liste os arquivos analisados e o inventário de rotas. Siga direto para a Fase 2.

## Fase 2 — Auditoria

1. Leia `references/02-anti-patterns-catalog.md` e `references/03-audit-report-template.md`.
2. Percorra o catálogo **inteiro**, item por item, contra todos os arquivos. Para cada sinal encontrado, confirme as linhas relendo o trecho. Use busca textual para achar todas as ocorrências.
3. Execute sempre a varredura de APIs deprecated (AP-15), mesmo em projetos pequenos, e registre o resultado no relatório, inclusive quando nada for encontrado.
4. Olhe além da estrutura de pastas: um projeto que já tem `models/` e `routes/` ainda pode ter regra de negócio nas rotas, serialização duplicada, segredos no código e consultas N+1. Verifique também código que existe e ninguém chama.
5. Gere o relatório no formato do template, ordenado de CRITICAL para LOW.
6. Antes de imprimir, confira: as contagens do Summary batem com o número de achados; a ordem está correta; cada achado tem arquivo e linhas.
7. Imprima o relatório completo e termine com a pergunta:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

### PARADA OBRIGATÓRIA

**Encerre o seu turno imediatamente depois da pergunta.** Nenhuma chamada de ferramenta vem depois dela. A Fase 3 só começa quando uma mensagem posterior do usuário responder afirmativamente (`y`, `yes`, `s`, `sim`).

Isso vale também em sessão não interativa, com permissões liberadas ou com pedido inicial de "faça tudo": a invocação da skill não é a confirmação, porque o usuário ainda não viu o relatório. Se a resposta for negativa, encerre sem modificar nada. Se for ambígua, pergunte de novo.

## Fase 3 — Refatoração (somente após confirmação)

1. Leia `references/04-mvc-architecture.md` e `references/05-refactoring-playbook.md`.
2. **Salve o relatório** da Fase 2, sem a pergunta final, no caminho informado em `$ARGUMENTS`. Sem argumento, use `reports/audit-<nome-da-pasta-do-projeto>.md` na raiz do repositório git (ou no projeto, se não houver git).
3. **Linha de base antes de editar código.** Siga a seção "Validação" abaixo contra o código original e guarde as respostas em um diretório temporário **fora do projeto**. Se o original não subir, registre o erro; isso é um achado, e a linha de base passa a ser o inventário de rotas.
4. **Planeje:** liste a estrutura alvo, o mapa "arquivo antigo → arquivo novo" e a transformação do playbook que resolve cada achado. Adapte ao ponto de partida:
   - monólito: crie as camadas;
   - projeto parcialmente organizado: mantenha o que já está certo, mova o que está na camada errada e crie só o que falta. Não renomeie pastas que funcionam.
5. **Execute** em ordem: configuração → models → services (quando há regra de negócio) → controllers → rotas/views → middlewares e tratamento de erros → entry point. Corrija todos os achados CRITICAL e HIGH, depois MEDIUM e LOW. Remova os arquivos antigos que foram substituídos e atualize manifestos, scripts auxiliares (seed, exemplos de requisição), `README.md` do projeto, `.env.example` e `.gitignore`.
6. Mantenha o comando de inicialização e a porta padrão originais, com a porta sobrescrevível por variável de ambiente `PORT`.
7. **Valide** e corrija até passar.
8. **Reaudite:** passe o catálogo de novo no código novo. O que continuar lá entra em "Remaining findings" com o motivo.

### Validação

1. Prepare o ambiente com a ferramenta do ecossistema, isolado no projeto (ex.: `.venv` + `pip install -r requirements.txt`; `npm install`). Confira que essas pastas estão no `.gitignore`.
2. Escolha uma porta livre. Se a aplicação original tem a porta fixa no código e ela está ocupada, rode a linha de base a partir de uma cópia temporária com a porta trocada.
3. Suba a aplicação em segundo plano, com log em arquivo temporário. Se o projeto tem seed, rode-o antes.
4. Chame **cada rota do inventário** com uma requisição válida e, onde existir, um caso de erro (404, 400, 401). Use banco descartável. Deixe por último as rotas destrutivas.
5. Compare com a linha de base: status e formato do corpo (chaves e tipos). Toda diferença precisa ser uma correção intencional listada em "Intentional behaviour changes". Diferença não intencional é regressão: conserte.
6. Encerre todos os processos que você subiu e confirme que a porta ficou livre.

Se não for possível executar comandos neste ambiente, não declare sucesso: informe que a validação não rodou, o motivo e os comandos que o usuário deve executar.

### Saída final

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de arquivos>

## Findings resolved
<AP-id / título → transformação T-id → onde ficou>

## Validation
  <✓|✗> Application boots without errors
  <✓|✗> Endpoints respond correctly (<passaram>/<total>)
  <tabela: método, rota, status antes, status depois>

## Intentional behaviour changes
<mudanças de contrato por correção de segurança ou bug, ou "nenhuma">

## Configuration
<variáveis de ambiente novas e como rodar>

## Remaining findings
<o que ficou e por quê, ou "nenhum">
================================
```

Marque `✓` somente no que você executou e observou. Não faça commit nem push, a menos que o usuário peça.

## Erros comuns

| Erro | Correção |
|---|---|
| Começar a editar depois do relatório porque o pedido "era para refatorar" | Parar após a pergunta e esperar resposta |
| Relatar só a estrutura ("falta camada") | Percorrer o catálogo inteiro: segurança, desempenho, validação, deprecated, legibilidade |
| Linhas aproximadas ou arquivo inteiro como localização | Citar o trecho exato; várias ocorrências viram uma lista de intervalos |
| Apagar ou renomear rota para "limpar" | O contrato de rotas é preservado; ver `references/04-mvc-architecture.md` |
| "Aplicação funciona" porque o boot passou | Chamar todas as rotas e comparar com a linha de base |
| Trocar a stack (outro framework, outro banco) | Refatorar dentro da stack existente |
