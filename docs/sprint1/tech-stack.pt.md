# Stack tecnológica (Sprint 1)

[English](tech-stack.en.md)

Exigido pelo enunciado (relatório, ponto 4: tecnologias utilizadas e respetivo propósito). Restrições do enunciado: **tecnologias/linguagens/plataformas de livre acesso** (devido ao perfil dos utilizadores das AMAP), **design REST**, e escolhas que não limitem as boas práticas, a arquitetura ou a solução final. As escolhas têm de ser justificadas.

**Estado: principais escolhas decididas na reunião de planning de 3 de dezembro de 2026** (ver [planning-meeting-agenda](scrum/03_12/planning-meeting-agenda.pt.md), secção 4): Python (backend), MongoDB (base de dados), React (frontend), notificações na aplicação para a demonstração, interface em inglês com tradução para português, OpenAPI/Swagger para a documentação da API, imagens dos produtos guardadas no repositório do GitHub. O raciocínio de cada escolha não ficou nas notas da reunião; é acrescentado abaixo por quem escreve este documento, e o esqueleto da aplicação em [app](../../app/README.pt.md) implementa estas escolhas.

## Decisões

Coluna Origem: **Reunião** = decidido na reunião de planning de 3 de dezembro de 2026 (o raciocínio não ficou registado, por isso a justificação abaixo é o raciocínio técnico de quem escreve este documento); **Proposta** = escolhido ao construir o esqueleto da aplicação, a confirmar pela equipa. A experiência de cada elemento com cada opção não foi recolhida, por isso não é usada como critério aqui.

| Área | Opções comparadas | Critérios | Decisão | Origem | Justificação |
|---|---|---|---|---|---|
| Backend / API REST | Python (FastAPI, Django REST), Node.js, Java, .NET | Licença livre, suporte REST, rapidez de desenvolvimento (cerca de 10 dias) | Python com FastAPI | Reunião (Python); Proposta (FastAPI) | O Python foi decidido na reunião. O FastAPI foi escolhido porque cria endpoints REST com pouco código, valida pedidos com modelos tipados e gera automaticamente a documentação OpenAPI/Swagger (também decisão da reunião). O Django REST exigiria mais configuração para o mesmo resultado. |
| Base de dados | PostgreSQL, MySQL, SQLite, MongoDB | Licença livre, facilidade de instalação, partilhada por três elementos | MongoDB (Atlas plano gratuito M0 partilhado pela equipa; imagem Docker para uso local) | Reunião | Decidido na reunião. Uma base documental não precisa de migrações de esquema enquanto o modelo ainda muda, num sprint curto, e o Atlas dá aos três elementos uma base partilhada sem instalar nada. Contrapartida: não há chaves estrangeiras nem transações entre tabelas por defeito, por isso a integridade dos saldos e das subscrições (S1-US4, S1-US5) tem de ser garantida no código. |
| Frontend | React, Vue, páginas geradas no servidor | Funciona em smartphone de 360 px (NFR-U-03), interface simples para baixa literacia digital (NFR-U-01) | React 18 com TypeScript e Vite | Reunião (React); Proposta (TypeScript, Vite) | React decidido na reunião. O TypeScript apanha cedo erros entre o código dos elementos; o Vite dá um servidor de desenvolvimento rápido. O layout é adaptável (a navegação desliza na horizontal em ecrãs pequenos). |
| Estilo da interface | Frameworks de UI (Material UI, Bootstrap, Tailwind), CSS simples | Aspeto consistente, tamanho pequeno, liberdade de desenho | Variáveis CSS simples, framer-motion para animação, tipo de letra Inter | Proposta | Aspeto pedido (limpo, tipo Apple, gradientes verdes, animações). Ter todas as cores num só ficheiro (`styles.css`) mantém os ecrãs dos três elementos consistentes sem framework. As animações respeitam a opção de reduzir movimento. |
| Língua da interface | Só português, só inglês, ambas | Requisitos de localização do SRS | Inglês como língua de referência, tradução para português com i18next, botão no cabeçalho | Reunião | A reunião decidiu inglês com um tradutor para português. O i18next guarda os textos em dois ficheiros JSON, por isso acrescentar uma língua ou corrigir um texto não toca no código. |
| Autenticação / papéis | Cookies de sessão, JWT | Acesso por papéis (NFR-S-04), hash de palavras-passe (NFR-S-03) | JWT (PyJWT) com hash bcrypt das palavras-passe; verificação do papel por uma dependência em cada endpoint | Proposta | O JWT mantém a API sem estado, o que se adequa a um frontend React separado. O bcrypt é um hash lento padrão para palavras-passe. O papel de cada utilizador (produtor, co-produtor, gestor da AMAP) e a sua AMAP ficam guardados no utilizador, por isso cada história pode filtrar por AMAP (multi-AMAP). |
| Notificações | E-mail, na aplicação | Notificação automática na S1-US2; envio em 5 min (NFR-P-03) | Notificações na aplicação guardadas no MongoDB, consultadas pelo frontend a cada 15 s | Reunião (na aplicação); Proposta (consulta periódica) | Na aplicação foi decidido para a demonstração. Consultar a cada 15 s é o mecanismo mais simples e cumpre o limite de 5 min; WebSockets acrescentariam complexidade sem requisito que o exija. |
| Armazenamento de imagens | Ficheiros locais, base de dados, armazenamento de objetos | Simplicidade | Ficheiros no repositório do GitHub | Reunião | Esclarecido pela Joana depois da reunião. A pasta e a forma como a API serve os ficheiros ficam por definir com a S1-US1. |
| Documentação da API | OpenAPI/Swagger | Contrato visível para o cliente | OpenAPI gerado pelo FastAPI, Swagger UI em `/docs` | Reunião | Gerada a partir do código, por isso não se afasta dos endpoints reais. |
| Testes / CI | Unitários, de API, manuais | Tempo disponível | pytest no backend (testes de fumo agora; testes do cálculo de saldos para a S1-US5); sem CI | Proposta | Não há tempo para montar CI num sprint de 3 semanas com 3 elementos. O build do frontend (`npm run build`) corre-se à mão. |
| Controlo de versões e quadro | Git + GitHub | Já em uso | Git, um ramo por história, merge após revisão cruzada | Reunião | Repositório existente; fluxo acordado na reunião (ponto 5.2). |

## Lista final (para o relatório)

| Tecnologia | Versão | Propósito | Licença |
|---|---|---|---|
| Python | 3.11 | Linguagem do backend | PSF License |
| FastAPI | 0.165 | API REST e OpenAPI/Swagger | MIT |
| Uvicorn | 0.55 | Servidor que executa a API | BSD-3-Clause |
| PyMongo | 4.20 | Driver do MongoDB | Apache-2.0 |
| PyJWT | 2.15 | Tokens de acesso assinados | MIT |
| bcrypt | 5.1 | Hash de palavras-passe | Apache-2.0 |
| pytest | 8 | Testes do backend | MIT |
| MongoDB (Atlas plano gratuito M0, imagem Docker `mongo:7` em local) | gerida pelo Atlas / 7 | Base de dados | Server Side Public License (uso gratuito); plano gratuito do Atlas |
| React | 18.3 | Interface de utilizador | MIT |
| TypeScript | 5.6 | Código do frontend tipado | Apache-2.0 |
| Vite | 5.4 | Build e servidor de desenvolvimento do frontend | MIT |
| React Router | 6.27 | Navegação entre ecrãs | MIT |
| framer-motion | 11 | Animações | MIT |
| i18next, react-i18next | 23 / 15 | Textos em inglês e português | MIT |
| Inter (fontsource) | 5 | Tipo de letra da interface | SIL Open Font License |
| Docker Compose | 29 | MongoDB local | Apache-2.0 |
| Git, GitHub | | Controlo de versões | GPL-2.0 (Git); o GitHub é um serviço de plano gratuito |

As versões são as instaladas no repositório a 5 de dezembro de 2026 (ver `app/backend/requirements.txt` e `app/frontend/package.json`). As licenças vêm dos ficheiros públicos de licença dos projetos e devem ser reverificadas antes de entregar o relatório.
