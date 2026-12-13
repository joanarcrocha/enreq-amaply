# Esqueleto da aplicação amaply

[English](README.en.md)

Esqueleto da plataforma amaply para o Sprint 1, construído pela Joana Rocha (história Habilitador) para que o Bendik Halstensen e o Rodrigo Monteiro possam desenvolver as suas histórias em paralelo. Inclui início de sessão funcional com papéis, interface animada, tradução inglês/português e um módulo vazio por história.

## Stack e justificação

| Camada | Escolha | Porquê |
|---|---|---|
| API | Python 3.11 + FastAPI | Python foi decidido na reunião de planning de 3 de dezembro de 2026. O FastAPI foi escolhido depois (proposta, a confirmar pela equipa) porque gera a documentação OpenAPI/Swagger que a reunião também decidiu, em `/docs`, sem trabalho extra. |
| Base de dados | MongoDB 7 (Docker) | Decidido na reunião. Instância local através de `docker-compose.yml`. |
| Frontend | React 18 + TypeScript + Vite | React decidido na reunião. O Vite dá um servidor de desenvolvimento rápido e reencaminha `/api` para o backend. |
| Interface | framer-motion, variáveis CSS simples, tipo de letra Inter | Animações e estilo tipo Apple pedidos pela Joana; sem framework de UI, por isso todo o aspeto está em `frontend/src/styles.css`. |
| Tradução | i18next | O inglês é a língua de referência e o português é a tradução (decisão da reunião). Os textos estão em `frontend/src/i18n/en.json` e `pt.json`. |
| Autenticação | JWT (PyJWT) + bcrypt | Acesso por papéis (NFR-S-04) e palavras-passe com hash (NFR-S-03). |
| Notificações | In-app, guardadas no MongoDB, consultadas a cada 15 s | Decidido para a demonstração. Auxiliar no backend: `services/notifications.py` (`notify(...)`). |

## Executar

Pré-requisitos: Python 3.11+, Node 18+, Docker.

```
cd app
docker compose up -d                       # MongoDB

cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt     # Windows (em macOS/Linux: .venv/bin/pip)
.venv\Scripts\python -m amaply_api.seed           # utilizadores de demonstração
.venv\Scripts\python -m uvicorn amaply_api.main:app --reload --port 8000

cd ../frontend                             # noutro terminal
npm install
npm run dev                                # http://localhost:5173
```

Documentação da API (Swagger): http://localhost:8000/docs. Testes do backend: `.venv\Scripts\python -m pytest` em `backend`.

Utilizadores de demonstração (só para desenvolvimento, palavra-passe `amaply123`): `coordinator@example.com` (gestor e coprodutor da AMAP Porto), `producer@example.com` (produtor na AMAP Porto, coprodutor na AMAP Braga), `coproducer@example.com` (coprodutor da AMAP Porto). Os dois primeiros mostram que uma conta pode ter vários papéis (SRS FR-02) e pertencer a várias AMAPs (SRS FR-03). Remover o bloco de demonstração em `frontend/src/pages/Login.tsx` e mudar o `JWT_SECRET` antes de qualquer utilização real.

## Base de dados partilhada (MongoDB Atlas, plano gratuito)

Para os três elementos trabalharem sobre os mesmos dados, usa-se um cluster MongoDB Atlas (plano gratuito M0) em vez da instância local em Docker. A aplicação não muda: só muda o `MONGO_URL`.

Configuração, feita uma vez por um elemento (Joana):

1. Criar uma conta gratuita em mongodb.com/atlas e um cluster gratuito (M0), de preferência numa região europeia.
2. Database Access: criar um utilizador da base de dados (nome e palavra-passe forte) para a equipa.
3. Network Access: permitir acesso de qualquer lugar (`0.0.0.0/0`). É necessário porque os elementos ligam-se a partir de redes diferentes; só é aceitável num trabalho de curso com dados de demonstração e palavra-passe forte.
4. Connect, Drivers: copiar a string de ligação (`mongodb+srv://...`).
5. Partilhar a string com os outros dois elementos em privado (não no repositório, no histórico de conversa da cadeira nem no relatório).
6. Cada elemento copia `backend/.env.example` para `backend/.env` e define `MONGO_URL` com essa string. O `.env` não vai para o git.
7. Um elemento corre `python -m amaply_api.seed` uma vez; o seed é idempotente, por isso repetir não causa problemas.

Regras para uma base partilhada: todos veem os dados de todos, por isso combinar os nomes das coleções por história antes de as criar (sugestão: uma coleção por módulo, com o nome do módulo, por exemplo `products`, `periods`, `offers`); não apagar coleções; usar outro `DB_NAME` (por exemplo `amaply_joana`) para experiências que possam estragar dados partilhados. O plano gratuito tem 512 MB, suficiente para a demonstração.

## Como cada elemento acrescenta uma história

1. Mexer só nos próprios ficheiros, para evitar conflitos de merge: no backend `backend/amaply_api/routers/<módulo>.py`, no frontend uma página nova em `frontend/src/pages/`, mais os textos do módulo em `en.json` e `pt.json`.
2. Backend: substituir o endpoint de exemplo. Filtrar sempre por `user.amap_id` (multi-AMAP) e declarar os papéis permitidos com `require_roles(...)`. `user.amap_id` e `user.role` são a AMAP e o papel com que o utilizador está a atuar (ver abaixo).

### Contas, AMAPs e papéis

Fonte: SRS FR-02 (uma conta pode ter vários papéis) e FR-03 (uma conta pode pertencer a várias AMAPs). A secção 2.2 do SRS dá o exemplo de um produtor que é coprodutor de outra AMAP, por isso os papéis guardam-se por AMAP: cada documento de utilizador tem `memberships: [{amap_id, roles: [...]}]` e os nomes das AMAPs estão na coleção `amaps`.

Cada pedido atua numa AMAP e num papel de cada vez. A interface mostra um seletor junto às notificações quando o utilizador tem mais de uma opção e envia a escolha nos cabeçalhos `X-Amap-Id` e `X-Role`. O backend (`deps.py`, `current_user`) valida-a contra as memberships e recusa com 403 uma AMAP ou um papel que o utilizador não tenha; sem cabeçalhos usa a primeira AMAP e o seu primeiro papel. Porquê este desenho: o código das histórias escrito antes desta alteração continua a funcionar, porque continua a ler um único `user.amap_id` e `user.role`, e uma pessoa que é produtora e coprodutora vê apenas os ecrãs do papel escolhido, conforme o controlo de acesso por papel (NFR-S-04).

Para consultar utilizadores, não filtrar por `amap_id`/`role` do documento do utilizador; usar as funções de `deps.py`: `members_filter(amap_id, role)` (por exemplo `db.users.find(members_filter(user.amap_id, Role.producer))`) e `roles_in(user_doc, amap_id)`. Durante a transição, o seed continua a escrever os campos antigos `amap_id` e `role` com a primeira membership; serão removidos quando todas as histórias usarem estas funções.
3. Frontend: em `frontend/src/App.tsx`, trocar `<Placeholder module={m} />` pela página real do módulo. A navegação, o cartão do painel e a proteção por papel já vêm de `frontend/src/lib/modules.ts`.
4. Usar os auxiliares `api()` (`lib/api.ts`) e `useAuth()` (`lib/auth.tsx`); reutilizar as classes CSS `glass`, `btn`, `field`, `grid`, `tile`, `badge`.
5. Git: um ramo por história, merge após revisão cruzada (decisão da reunião).

| História | Ficheiro do backend | Rota | Responsável (proposta) | Papel |
|---|---|---|---|---|
| S1-US1 | `routers/catalogue.py` | `/catalogue` | Bendik | Produtor |
| S1-US2 | `routers/periods.py` | `/periods` | Rodrigo | Gestor da AMAP |
| S1-US3 | `routers/offers.py` | `/offers` | Joana | Produtor |
| S1-US4 | `routers/subscriptions.py` | `/subscriptions` | Rodrigo | Co-produtor |
| S1-US5 | `routers/billing.py` | `/billing` | Rodrigo | Gestor da AMAP |
| S1-US6 | `routers/deliveries.py` | `/deliveries` | Bendik | Produtor |
| S1-US7 | `routers/kpis.py` | `/kpis` | Bendik | Gestor da AMAP |

## O que ainda não está feito

- O Habilitador é mínimo: início de sessão, `/me`, várias AMAPs e papéis por conta, com seletor do ativo. O registo, a recuperação de palavra-passe e a gestão de AMAPs ainda faltam à Joana.
- As imagens dos produtos ficam no repositório GitHub (esclarecimento da reunião); a pasta e a forma de as servir definem-se com a S1-US1.
- Sem CI. O build do frontend (`npm run build`) e os testes do backend correm-se à mão.

## Catálogo de produtos (US1)

O registo de entregas US6 está implementado. Ver [contrato de entregas](../docs/sprint1/us6-delivery-contract.pt.md) para alocações exigidas a US4, API, demonstração e verificação. A lista fica vazia até existirem alocações; não se inserem dados automaticamente na base partilhada.

Produtores podem criar, editar e listar produtos simples/compostos e carregar fotografias. Ver [contrato US1/US3](../docs/sprint1/us1-us3-contract.pt.md) para API, decisões, persistência de imagens e verificação. Dependências de desenvolvimento/teste: `pip install -r requirements-dev.txt`. US3 e revisão de contas continuam separados.

## Indicadores de gestão (US7)

Coordenadores podem selecionar período em Indicadores para consultar valores entregues/subscritos, médias por membro distinto e cobertura de entregas em falta. Ver [contrato KPI](../docs/sprint1/us7-kpi-contract.pt.md) para fórmulas/testes. `python tests/atlas_bendik.py --browser` verifica US1/US6/US7 na base Atlas isolada e limpa fixtures próprias. Nunca fazer commit de `.env`.
