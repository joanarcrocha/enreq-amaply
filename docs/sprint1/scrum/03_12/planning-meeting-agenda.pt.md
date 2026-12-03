# Reunião de planning: decisões a tomar (Sprint 1)

[English](planning-meeting-agenda.en.md)

Documento de trabalho para a reunião da equipa. A coluna "Decisão" é preenchida durante a reunião e o resultado é depois copiado para o [scrum-log](../scrum-log.pt.md). Propostas relacionadas: [sprint-planning](sprint-planning.pt.md), [backlog](../../backlog.pt.md), [story-mapping](../../story-mapping.pt.md), [tech-stack](../../tech-stack.pt.md). Prazo: 13 de dezembro de 2026.

Data da reunião: 3 de dezembro de 2026  Presentes: 3 (todo o grupo)  Duração: 35 min

## 1. Equipa e capacidade (10 min)

| N.º | Decisão | Proposta | Decisão |
|---|---|---|---|
| 1.1 | Disponibilidade de cada elemento por dia até 13 de dezembro | Cada elemento indica as horas por dia; a distribuição ajusta-se a isso | Todos conseguem trabalhar de forma equilibrada (disponibilidade igual); horas por dia não registadas |
| 1.2 | Scrum Master | Joana Rocha | Scrum Master: Joana Rocha. Product Owner: Bendik Halstensen |
| 1.3 | Informar o docente de que o grupo tem 3 elementos (o enunciado prevê 4 ou 5) e perguntar se o âmbito é ajustado | Sim, na próxima aula | Feito: o grupo já falou com o docente (resultado sobre o âmbito não registado) |

## 2. Âmbito (15 min)

| N.º | Decisão | Proposta | Decisão |
|---|---|---|---|
| 2.1 | Manter a história Habilitador (autenticação, papéis, multi-AMAP) no backlog | Sim: todas as histórias precisam de um utilizador autenticado com papel | Sim, a história Habilitador mantém-se |
| 2.2 | Story mapping | MVP: Habilitador, US1 a US4. MVI1: US6, US5. MVI2: US7. Justificação em [story-mapping](../../story-mapping.pt.md) | Não relevante (sem decisão necessária) |
| 2.3 | Nível de compromisso | Compromisso: todas menos a US7. A US7 é meta adicional | A US7 foi ignorada na reunião e voltou a entrar depois, por decisão da Joana (3 de dezembro de 2026): as 7 histórias estão no âmbito; divisão por elemento a fixar |
| 2.4 | Versão mínima da US5 se o tempo faltar | Cálculo com saldo transitado, sem exceções | Não relevante (sem decisão necessária) |
| 2.5 | Confirmar que o "coordinator" do SRS é o "Gestor da AMAP" do enunciado | Sim, a validar com o cliente | Confirmado: coordinator é o Gestor da AMAP |

## 3. Distribuição do trabalho (15 min)

| N.º | Decisão | Proposta | Decisão |
|---|---|---|---|
| 3.1 | Responsável por história | Joana: US1, US6, US7. Bendik: fundações, Habilitador, US3. Rodrigo: US2, US4, US5 | Joana e Bendik trocam as histórias propostas para cada um; a fixar (ver pontos em aberto) |
| 3.2 | Horas por história | Estimativas em [sprint-planning](sprint-planning.pt.md), a rever por cada responsável | Não relevante (sem decisão necessária) |
| 3.3 | Revisão cruzada de cada história | Cada história é revista por um elemento diferente do responsável | Não relevante (sem decisão necessária) |
| 3.4 | Quem escreve cada secção do relatório | Joana: 1 e revisão final. Bendik: 2, 3, 4, 6. Cada responsável: a sua secção 5 | Cada elemento escreve as secções das suas histórias; a Joana faz a revisão final |

## 4. Stack tecnológica (30 min)

Restrições do enunciado: tecnologias de livre acesso, design REST, escolhas justificadas. A stack deve ser a que a equipa melhor conhece, porque há cerca de 10 dias. A experiência de cada elemento com cada opção deve ser dita antes de escolher.

| N.º | Área | Opções a comparar | Critérios | Decisão |
|---|---|---|---|---|
| 4.1 | Backend REST | Python (FastAPI ou Django REST), Node.js (Express ou NestJS), Java (Spring Boot), .NET | Experiência da equipa, suporte REST, rapidez de desenvolvimento | Python (framework não registada) |
| 4.2 | Base de dados | PostgreSQL, MySQL, SQLite (só para demonstração) | Modelo relacional, licença livre, facilidade de instalação | MongoDB |
| 4.3 | Frontend | Web responsiva (React, Vue ou páginas geradas no servidor) | Suporte a smartphone de 360 px, simplicidade para baixa literacia digital | React |
| 4.4 | Autenticação e papéis | Biblioteca da framework escolhida, JWT ou sessão | Acesso por papéis, hash de palavras-passe | Não relevante (sem decisão necessária) |
| 4.5 | Notificações (US2) | E-mail (servidor SMTP de teste), na aplicação, ou ambas | Depende da resposta do cliente em 6.1 | Notificações na aplicação (versão de demonstração) |
| 4.6 | Armazenamento de imagens (US1) | Ficheiros locais, base de dados, armazenamento de objetos gratuito | Simplicidade | As imagens dos produtos ficam guardadas no repositório do GitHub (esclarecido pela Joana depois da reunião) |
| 4.7 | Documentação da API | OpenAPI/Swagger | Contrato visível para o cliente | Tanto OpenAPI como Swagger são aceites |
| 4.8 | Testes | Testes unitários do cálculo de saldos e testes da API | Tempo disponível | Não relevante (sem decisão necessária) |
| 4.9 | Língua da interface | Português (piloto no Porto), inglês opcional | Requisitos de localização do SRS | Língua principal inglês, com tradutor para português |

## 5. Método de trabalho (15 min)

| N.º | Decisão | Proposta | Decisão |
|---|---|---|---|
| 5.1 | Quadro de tarefas | Um quadro com as tarefas da proposta (GitHub Projects ou semelhante) | Não relevante (sem decisão necessária) |
| 5.2 | Fluxo de Git | Uma branch por história e merge para `main` após revisão cruzada | De acordo com a proposta |
| 5.3 | Quem faz commits | Cada elemento faz commit do seu trabalho com a sua identidade | De acordo |
| 5.4 | Definição de Pronto | Código funciona na demonstração, API segue REST, a história tem screenshots e a sua secção do relatório, revista por outro elemento | Não relevante (sem decisão necessária) |
| 5.5 | Daily scrum | No início de cada aula prática mais um ponto de situação curto online nos outros dias; atas pela Scrum Master | Datas: 3, 5, 9 e 12 de dezembro; horas a decidir |
| 5.6 | Congelamento interno de código e relatório | Código congelado a 11 de dezembro, revisão do relatório a 12 de dezembro | Congelamento do código a 12 de dezembro às 23:59 (esclarecido pela Joana depois da reunião). O relatório é escrito por secções durante o sprint; a 13 de dezembro trabalha-se apenas no relatório |
| 5.7 | Data e formato da sprint review | A combinar com o docente; demonstração do fluxo completo | Não relevante (sem decisão necessária) |
| 5.8 | Formato e canal de entrega do relatório | A confirmar com o docente | Não relevante (sem decisão necessária) |

## 6. Reunião com o cliente (15 min)

Decidir a data (proposta: nos próximos 3 dias, porque as US3, US4, US5 e US7 dependem das respostas) e quem participa. Perguntas a fazer, cada uma ligada à história que afeta:

| N.º | Pergunta | História |
|---|---|---|
| 6.1 | Notificação aos produtores quando começa um período: e-mail, na aplicação ou ambos? | US2 |
| 6.2 | Que formas de pagamento existem e como se pode fracionar um pagamento (prestações, percentagens, datas)? | US3, US4 |
| 6.3 | Quem paga a quem: o co-produtor paga à AMAP ou diretamente ao produtor? | US5 |
| 6.4 | O que é o "saldo transitado de períodos anteriores" e como se liquida (crédito, dívida, reembolso)? | US5 |
| 6.5 | Como se define o preço de um produto composto: preço fixo ou soma das partes? As partes podem ser vendidas isoladamente na mesma oferta? | US1, US3 |
| 6.6 | A quantidade entregue pode exceder a subscrita, e como se cobra a diferença? | US6 |
| 6.7 | Fórmula exata de cada KPI (valor entregue por produtor, por entrega, por período; valor médio subscrito por co-produtor) | US7 |
| 6.8 | Podem existir vários períodos de subscrição sobrepostos na mesma AMAP? | US2 |
| 6.9 | Que comentários dos stakeholders ao SRS se aplicam aos requisitos não funcionais deste sprint? | Todas |

## 7. Encerramento (5 min)

- Registar decisões e pontos em aberto no [scrum-log](../scrum-log.pt.md) (secção de planning) e atualizar os responsáveis no [backlog](../../backlog.pt.md).
- Preencher a stack em [tech-stack](../../tech-stack.pt.md).
- Próximo daily scrum: 5 de dezembro de 2026

## Resultado da reunião com o cliente (secção 6)

A reunião com o cliente realiza-se durante o sprint; a data não está definida. As perguntas da secção 6 continuam sem resposta.

## Pontos em aberto após a reunião

- Distribuição: a US7 voltou ao âmbito, por isso há 7 histórias para 3 elementos (2, 2 e 3). A reunião decidiu que a Joana e o Bendik trocam as histórias propostas (Joana: fundações, Habilitador, US3; Bendik: US1, US6, US7; Rodrigo: US2, US4, US5), o que dá 1, 3 e 3 histórias, por isso a divisão final tem de ser fixada. As opções estão na resposta a esta atualização e em [sprint-planning](sprint-planning.pt.md).
- Horas dos daily scrums de 3, 5, 9 e 12 de dezembro.
- Framework em Python.
- Resultado da conversa com o docente sobre a dimensão do grupo.

Fonte: notas tiradas pela Joana Rocha durante a reunião. Os itens "Não relevante" não tiveram decisão.
