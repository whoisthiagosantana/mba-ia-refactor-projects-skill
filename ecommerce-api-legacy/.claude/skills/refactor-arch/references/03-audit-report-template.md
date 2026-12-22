# Template do relatório de auditoria (Fase 2)

Use exatamente esta estrutura e esta ordem. Substitua o que está entre `<>`.

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem + framework e versão>
Files:   <N> analyzed | ~<linhas> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <Título do anti-pattern>
ID: F-01 (AP-<nn>)
File: <caminho>:<linha ou início-fim>[, <início-fim>...][; <outro caminho>:<linhas>]
Description: <o que o código faz, citando o trecho ou os nomes envolvidos>
Impact: <consequência concreta neste projeto>
Recommendation: <ação específica> (T-<nn>)

<demais achados>

## Deprecated APIs
| API obsoleta | Local (arquivo:linha) | Equivalente moderno | Achado |
|---|---|---|---|
| <api> | <local> | <substituto> | F-<nn> |

## Routes to preserve
| Método | Rota | Origem |
|---|---|---|
| <método> | <caminho> | <arquivo:linha> |

================================
Total: <n> findings
================================
```

Depois do bloco, em linha própria, a pergunta (que não é salva no arquivo):

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Regras de preenchimento

1. **Ordem:** todos os CRITICAL, depois HIGH, MEDIUM, LOW. Numeração `F-01`, `F-02`… segue essa ordem.
2. **Localização:** caminho relativo à raiz do projeto e linhas exatas. Várias ocorrências: liste todas (`rotas.py:12, 40-44, 91`). Evite `arquivo:1-N` salvo quando o achado é o arquivo inteiro (god file).
3. **Segredos:** identifique o segredo pelo nome e local; não repita o valor completo no relatório (mostre no máximo o começo, seguido de `…`).
4. **Impacto** descreve o que acontece neste sistema, não a definição genérica.
5. **Deprecated:** a seção existe sempre. Sem ocorrências: `Nenhuma encontrada. Verificado: <lista do que foi procurado>.`
6. **Summary e Total** precisam bater com os achados listados.
7. **Recomendação executável:** em CRITICAL e HIGH, recomende o que a Fase 3 vai de fato fazer pelas regras da arquitetura alvo (execução arbitrária é removida; rota sensível passa a exigir token, papel e posse). Se escrever "eliminar", a rota não pode continuar executando.
8. Mínimo esperado em um projeto legado: 5 achados. Se encontrar menos, percorra o catálogo de novo; se o código de fato não tiver mais, diga isso. Não invente achado para completar número.
