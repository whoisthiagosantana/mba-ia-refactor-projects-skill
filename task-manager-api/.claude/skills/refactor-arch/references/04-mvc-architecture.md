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

Preservar:
- todas as rotas do inventário (método e caminho);
- nomes de campos de entrada e de resposta, tipos e formato de datas;
- status HTTP e idioma das mensagens;
- comando de inicialização, porta padrão e dados de seed.

Mudanças permitidas, sempre listadas em "Intentional behaviour changes":
- retirar dado sensível de respostas (senha, hash, segredo, configuração interna);
- trocar erro interno vazado por mensagem genérica;
- responder 400/404 onde antes havia 500 ou sucesso falso;
- proteger superfície perigosa (abaixo).

## Proteção sem quebrar o contrato

- **Execução arbitrária** (SQL/código vindo da requisição) e **apagamento em massa**: a rota continua registrada, desligada por padrão (`403` com mensagem), habilitada somente por variável de ambiente explícita **e** token de administrador em cabeçalho. Documente como habilitar.
- **Demais rotas administrativas:** exija token quando `ADMIN_TOKEN` estiver definido; sem a variável, mantenha o comportamento e registre um aviso no boot. Documente em "Remaining findings".
- **Autenticação nas rotas comuns:** emita token assinado no login (mantendo o nome do campo), mas não passe a exigir autenticação onde o original não exigia, salvo pedido do usuário. Registre como pendência.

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
