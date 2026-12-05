# Sprint planning (Sprint 1)

[English](sprint-planning.en.md)

**Atualização após a reunião de 3 de dezembro de 2026: a Joana e o Bendik trocam as histórias propostas para cada um, e a US7 volta ao âmbito como história de compromisso (a linha "Meta adicional" abaixo fica superada); ver [planning-meeting-agenda](planning-meeting-agenda.pt.md). A distribuição abaixo foi recalculada a 5 de dezembro de 2026 para aplicar essa troca: a Joana fica com as fundações, o Habilitador e a S1-US3; o Bendik com a S1-US1, a S1-US6 e a S1-US7; o Rodrigo mantém a S1-US2, a S1-US4 e a S1-US5. Estado desta proposta: preparada a 3 de dezembro de 2026, recalculada a 5 de dezembro de 2026, ainda não acordada pela equipa. Não é o registo de uma reunião realizada; a reunião em si é registada no [scrum-log](../scrum-log.pt.md) quando acontecer.** As horas são estimativas de quem preparou a proposta, a rever pela equipa. A disponibilidade individual ainda não foi recolhida e tem de ser confirmada antes de a distribuição ficar final.

## Contexto e capacidade

O enunciado prevê grupos de 4 ou 5 alunos ([enunciado](../../../assignment/engreq_tp2_2026_27_sprint1.pdf), secção 1.1). O grupo tem 3, pelo que o mesmo âmbito recai sobre menos pessoas: com 5 elementos cada um assumiria cerca de 20% do trabalho, com 3 assume cerca de 33%, ou seja, mais 67% por pessoa. A proposta (1) protege o caminho crítico, (2) separa o que é compromisso do que é meta adicional e (3) mantém a carga igual entre elementos. É aconselhável informar o docente de que o grupo tem 3 elementos e perguntar se o âmbito esperado é ajustado; isso não é assumido aqui.

Sprint: 23 de novembro a 13 de dezembro de 2026. Data do planning: a registar.

## Objetivo do sprint (proposta)

Entregar um fluxo funcional de ponta a ponta (catálogo, período, oferta, subscrição, entrega, cálculo de valores) sobre dados de piloto da AMAP Porto, com o relatório e a evidência do processo Scrum.

## Compromisso

| Nível | Histórias | Justificação |
|---|---|---|
| Compromisso | Habilitador, S1-US1, S1-US2, S1-US3, S1-US4, S1-US6, S1-US5, S1-US7 | MVP e MVI1 do [story mapping](../../story-mapping.pt.md): formam o fluxo principal. |
| Meta adicional (superada) | S1-US7 | Inicialmente meta adicional (MVI2; apenas lê dados produzidos pelas outras histórias). A Joana repô-la no compromisso depois da reunião, por isso é agora compromisso e é a primeira história a simplificar se faltar tempo. |
| Mínimo da S1-US5 | Cálculo com saldo transitado, sem exceções | É a regra mais complexa; as regras exatas dependem do cliente (ver [backlog](../../backlog.pt.md), pontos em aberto). |

## Distribuição (proposta)

Princípio: cada elemento é dono de histórias completas (desenho, código, testes e secção do relatório), o que mantém a responsabilidade clara e corresponde ao enunciado (um responsável por história). As reuniões partilhadas (planning 2 h, decisão da stack 3 h, confirmação do story mapping 1 h) não entram na tabela: 6 h para cada elemento. A Scrum Master assume a carga das cerimónias, por isso recebe um pouco menos de horas técnicas.

| Elemento | Itens atribuídos | Horas |
|---|---|---|
| Joana Rocha (Scrum Master) | Fundações e desenho: modelo de domínio 3 h, esboço da API 3 h, diagrama de componentes 2 h, matriz de autorizações 1 h; esqueleto da app 4 h; Habilitador (autenticação, papéis, multi-AMAP) 8 h; S1-US3 (10 + 1 + 1,5); secção 2 do relatório (2 h); revisão final do relatório (3 h); funções de Scrum: preparar a reunião com o cliente 2 h, atas dos dailies 2 h, confirmar formato de entrega 0,25 h, review 1 h, retrospetiva 1 h, atualização do backlog 1 h, push final 0,5 h | 46,25 h |
| Bendik Halstensen | S1-US1 (código 10 h, diagrama de atividade 1 h, relatório 1,5 h); S1-US6 (8 + 1 + 1,5); S1-US7 (6 + 1 + 1,5); dados de demonstração (3 h); requisitos não funcionais 4 h; secções 1, 3, 4 e 6 do relatório (1 + 2 + 1 + 2) | 44,5 h |
| Rodrigo Monteiro | S1-US2 (8 + 1 + 1,5); S1-US4 (10 + 1 + 1,5); S1-US5 (12 + 1 + 1,5); testes das regras de negócio e da API 6 h; ensaio da demonstração 1 h | 44,5 h |

Total atribuído: 135,25 h (média de 45,1 h) mais 6 h de reuniões partilhadas por elemento, cerca de 51 h cada. As diferenças entre elementos são inferiores a 2 h. Uma troca simples das histórias propostas daria 55,25 h à Joana e 35,5 h ao Bendik; para manter a carga igual, os requisitos não funcionais e as secções 3, 4 e 6 do relatório (9 h) passaram para o Bendik, enquanto a secção 2 fica com a Joana porque descreve as fundações que ela constrói. Este reequilíbrio é um pressuposto desta proposta, a confirmar pela equipa. A S1-US5, a história de maior risco, fica com o elemento com menos carga de cerimónias e inclui os respetivos testes.

## Dependências e ordem

1. Joana: esqueleto e Habilitador primeiro, porque todas as histórias precisam de um utilizador autenticado com papel.
2. Em paralelo, enquanto o Habilitador é construído, o Bendik e o Rodrigo desenham as suas histórias e desenvolvem contra um stub temporário da autenticação.
3. A S1-US3 (Joana) precisa da S1-US1 (Bendik) e da S1-US2 (Rodrigo); a S1-US4 (Rodrigo) da S1-US3; a S1-US6 (Bendik) do modelo de subscrição da S1-US4; a S1-US5 (Rodrigo) da S1-US4 e da S1-US6; a S1-US7 (Bendik) da S1-US5 e da S1-US6.

| Janela | Foco |
|---|---|
| 3 a 5 dez | Planning, decisão da stack, confirmação do story mapping, reunião com o cliente marcada; modelo de domínio e desenhos |
| 5 a 8 dez | Esqueleto e Habilitador; S1-US1 e S1-US2 |
| 8 a 10 dez | S1-US3, S1-US4, início da S1-US6 |
| 10 a 12 dez | S1-US5, S1-US6, S1-US7; testes; secções do relatório |
| 12 a 13 dez | Revisão do relatório, screenshots, demonstração, sprint review, retrospetiva |

## Riscos

| Risco | Mitigação |
|---|---|
| Apenas 3 elementos para um âmbito dimensionado para 4 ou 5 | S1-US7 é a primeira história a simplificar; S1-US5 com regra mínima; informar o docente |
| Respostas do cliente tardias (pagamentos, saldos, fórmulas dos KPIs) | Marcar a reunião nos primeiros dias e implementar com pressupostos documentados |
| A cadeia de dependências bloqueia os restantes | Esqueleto e Habilitador cedo; stubs de autenticação |
| Disponibilidade desigual (trabalhadores-estudantes) | Recolher as horas de cada elemento por dia antes de fechar a distribuição |

## A confirmar na reunião

- Disponibilidade de cada elemento até 13 de dezembro.
- Acordo com a distribuição, o nível de compromisso e a história Habilitador.
- Stack (ver [tech-stack](../../tech-stack.pt.md)).
