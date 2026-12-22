# Arquitetura alvo — MVC para APIs (Fase 3)

## Camadas e responsabilidades

| Camada | Faz | Não faz |
|---|---|---|
| **Config** | Lê ambiente em um só lugar, define padrões seguros | Guardar segredo literal |
| **Models** | Entidades, esquema, acesso a dados parametrizado, invariantes da entidade, serialização segura | Conhecer HTTP (`request`, `response`, status) |
| **Services** (quando há regra) | Casos de uso que cruzam entidades: pedido, pagamento, relatório, notificação; fronteira de transação | Conhecer HTTP; montar SQL por concatenação |
| **Controllers** | Receber entrada já roteada, validar, chamar model/service, montar a resposta | SQL, regra de negócio longa |
| **Views / Routes** | Mapear método e caminho para o controller; formatar saída | Lógica de qualquer tipo |
| **Middlewares** | Erros centralizados, autenticação, log, CORS | Regra de domínio |
| **Entry point** | Composition root: cria app, lê config, abre recursos, injeta dependências, registra rotas | Handlers inline, SQL |

Em API JSON, a "View" é a camada de rotas mais os serializadores.

Dependências em um só sentido: `routes → controllers → services → models → banco`. Camada interna nunca importa a externa. Services são opcionais: CRUD simples vai do controller ao model.

## Estrutura de referência

Python (Flask e similares):

```
projeto/
├── app.py                  # entry point: create_app() + execução
├── config/settings.py
├── models/<entidade>_model.py   (ou models/<entidade>.py já existente)
├── services/<caso_de_uso>_service.py
├── controllers/<entidade>_controller.py
├── routes/<entidade>_routes.py  (ou views/)
├── middlewares/error_handler.py
└── database.py             # conexão por requisição / extensão do ORM
```

JavaScript (Express e similares):

```
projeto/
├── src/app.js              # composition root
├── src/server.js           # opcional: listen (se app.js continuar sendo o start, faça o listen nele)
├── src/config/index.js
├── src/database/           # conexão, esquema, seed
├── src/models/<entidade>Model.js
├── src/services/<caso>Service.js
├── src/controllers/<entidade>Controller.js
├── src/routes/<entidade>Routes.js
└── src/middlewares/errorHandler.js
```

Outras linguagens: aplique as mesmas responsabilidades com as convenções do framework. Se o framework já define MVC (Rails, Django, Spring), siga a convenção dele em vez destas árvores. Mantenha os nomes de domínio no idioma já usado no projeto.

Pacote e módulo não podem ter o mesmo nome (ex.: `models.py` e `models/`): remova o módulo antigo ao criar o pacote.

## Contrato público

**Precedência:** fechar um achado CRITICAL ou HIGH vale mais que repetir o comportamento do original. Preservar nunca é motivo para deixar uma dessas falhas aberta. Ao mesmo tempo, o fluxo legítimo (quem tem a credencial e a permissão) continua funcionando.

Preservar:
- todas as rotas do inventário continuam registradas (método e caminho);
- nomes de campos de entrada e de resposta, tipos e formato de datas;
- status de sucesso para o chamador autorizado, status de erro que já estavam corretos e idioma das mensagens;
- comando de inicialização, porta padrão e registros do seed (nomes, e-mails, papéis e relações). Senhas de seed escritas no código **não** são preservadas.

Mudanças obrigatórias quando houver o achado, sempre listadas em "Intentional behaviour changes":
- retirar dado sensível de respostas (senha, hash, segredo, configuração interna);
- trocar erro interno vazado por mensagem genérica;
- responder 400/404 onde antes havia 500 ou sucesso falso;
- responder 401/403 onde antes a ação era aceita sem credencial ou sem permissão;
- remover a execução arbitrária (abaixo).

## Superfície perigosa e controle de acesso

### Execução arbitrária

Rota ou parâmetro que executa SQL, código ou comando vindo da requisição é **removido** na Fase 3. A rota continua registrada e responde `410 Gone` com mensagem de erro no formato do projeto, para qualquer chamador. O código que executava a entrada é apagado. Não existe variável de ambiente, token ou modo de desenvolvimento que o religue. (410 e não 404: o caminho do inventário continua respondendo e diz que a operação foi retirada de propósito.)

### Matriz de acesso

Antes de editar, classifique **cada rota do inventário** e aplique a classe no servidor:

| Classe | Quais rotas | Exige |
|---|---|---|
| Pública | login, cadastro, leitura de catálogo sem dado de usuário, raiz, health sem dado interno, checkout que cria a própria conta | nada (mas o cadastro ignora papel) |
| Autenticada | cria ou lista registros do próprio usuário | token verificado |
| Dono ou admin | lê, altera ou apaga conta, registro, pedido ou relatório de **um** usuário | token verificado e id do dono igual ao do token, ou admin |
| Admin | lista usuários; relatórios e listagens que agregam todos; escrita em catálogo ou dado compartilhado; muda papel, status de conta ou status de pedido; reset, apagamento em massa e demais rotas administrativas | token de usuário com papel admin, ou `ADMIN_TOKEN` |
| Removida | execução arbitrária | responde 410 |

Regras:
- **Token:** emitido no login, assinado e com expiração, no campo `token` no topo da resposta (mantenha o nome se o login já o devolve), enviado como `Authorization: Bearer <token>`. Assinatura e expiração são **verificadas em cada rota não pública**. Emitir sem verificar não resolve nada.
- **Papel:** lido do banco a cada requisição a partir do id do token; nunca do corpo, da query ou de cabeçalho do cliente. Conta inexistente ou desativada: 401.
- **Cadastro:** papel, permissão e status de conta enviados no corpo são ignorados. Só um admin autenticado cria ou promove admin. Ninguém eleva o próprio papel.
- **Conta alheia:** um usuário não lê nem altera senha, papel ou dados de outro (403). Vale também para id no corpo (`user_id`, `usuario_id`) e para listagens: quem não é admin recebe só os próprios registros. Registro sem dono é alterado só por admin.
- **Conta existente em fluxo público** (ex.: checkout com e-mail já cadastrado): só prossegue com a senha correta, senão 401.
- **`ADMIN_TOKEN`:** credencial administrativa de máquina no cabeçalho `X-Admin-Token`, comparada em tempo constante. É a única forma de admin quando o projeto não tem usuários com papel.
- **Fail-closed:** sem `ADMIN_TOKEN` configurado, o cabeçalho não vale e a rota continua exigindo credencial. Sem nenhuma credencial possível, a rota nega. Nunca fica aberta com aviso no boot.
- **Status:** credencial ausente, inválida ou expirada → 401; credencial válida sem permissão → 403.

## Seed

Senhas das contas de seed vêm de `SEED_ADMIN_PASSWORD` (contas admin) e `SEED_USER_PASSWORD` (demais). Sem a variável, gere uma aleatória; só um script de seed executado à mão pode mostrá-la, uma vez. A aplicação nunca a escreve em log.

## Configuração

- Todo segredo e ajuste de ambiente vem de variável de ambiente, com `.env.example` sem valores reais.
- Segredo obrigatório ausente: em produção, falhar no boot; em desenvolvimento, gerar valor aleatório efêmero e avisar. Nunca usar literal fixo como padrão.
- `debug` desligado por padrão. A aplicação precisa subir sem nenhuma variável definida, para o comando original continuar funcionando.

## Critérios de pronto

- [ ] Estrutura MVC criada; arquivos antigos substituídos foram removidos
- [ ] Nenhum segredo literal no código
- [ ] SQL parametrizado ou via ORM
- [ ] Controllers sem SQL; models sem HTTP
- [ ] Um único ponto de tratamento de erros
- [ ] Entry point claro
- [ ] Aplicação sobe e todas as rotas do inventário respondem
- [ ] Nenhuma execução de SQL, código ou comando vindo da requisição
- [ ] Cada rota não pública da matriz verifica token, papel e posse; negativas testadas (401/403)
- [ ] Nenhum achado CRITICAL ou HIGH aberto
