# Product backlog (Sprint 1)

[English](backlog.en.md)

Fonte das histórias: [enunciado](../assignment/engreq_tp2_2026_27_sprint1.pdf), secção 1.3. A coluna de rastreabilidade liga cada história aos requisitos e itens de backlog do SRS ([SRS](../srs/latex/amaply-srs.tex), Secções 3 e 11). **O mapeamento e as estimativas são rascunhos a confirmar pela equipa; nada aqui foi ainda validado com o cliente.**

Papéis: **Produtor**, **Co-produtor**, **Gestor da AMAP** ("coordinator" no SRS; a confirmar que é o mesmo papel).

| ID | História (resumo) | Papel | Depende de | Rastreio SRS (rascunho) | Responsável | Estimativa | Estado |
|---|---|---|---|---|---|---|---|
| S1-US1 | Definir catálogo de produtos (simples e compostos: nome, descrição, fotografia, preço de referência, unidades de entrega) | Produtor | Contas/papéis | FR-19, FR-20, FR-21 (US-12, US-13) | Bendik | 12,5 h | Implementado; revisão pendente |
| S1-US2 | Definir período de subscrição (início/fim, datas de entrega) e notificar produtores automaticamente | Gestor da AMAP | Contas/papéis | FR-17, FR-18 (US-11), FR-30 (US-19) | Rodrigo | 10,5 h | Por fazer |
| S1-US3 | Criar oferta no período (datas, produtos do catálogo, formas de pagamento e fracionamento) | Produtor | S1-US1, S1-US2 | FR-19, FR-20, FR-42 (US-12, US-24) | Joana | 12,5 h | Implementado; revisão pendente (contrato em [us3-offer-contract](us3-offer-contract.pt.md)) |
| S1-US4 | Subscrever a oferta (produtos, quantidades por data, forma e fracionamento do pagamento) | Co-produtor | S1-US3 | FR-24, FR-25 (US-14, US-15) | Rodrigo | 12,5 h | Por fazer |
| S1-US5 | Calcular valores a pagar pelos co-produtores e a receber pelos produtores, com saldos de períodos anteriores | Gestor da AMAP | S1-US4, S1-US6 | FR-38, FR-39, FR-41, FR-45 (US-23, US-24, US-26) | Rodrigo | 14,5 h | Por fazer |
| S1-US6 | Registar a entrega, ajustando quantidades face ao subscrito (positivas e negativas) | Produtor | S1-US4 | FR-28, FR-35, FR-36 (US-18, US-22) | Bendik | 10,5 h | Implementado com contrato de alocações; integração US4 pendente |
| S1-US7 | Consultar KPIs: valor entregue por produtor, por entrega e por período; valor médio subscrito por co-produtor por entrega e por período | Gestor da AMAP | S1-US5, S1-US6 | Enunciado US7; FR-19/24/28/38, DR-02–04 (ver contrato KPI) | Bendik | 8,5 h | Implementado; fórmulas pendentes de validação |
| Habilitador | Autenticação e papéis (Produtor, Co-produtor, Gestor da AMAP), modelo de dados multi-AMAP | Todos | Nenhuma | FR-01, FR-02 (US-01) | Joana | 8 h | Por fazer |

Notas:
- O Habilitador não é uma história do enunciado. Está listado porque todas as histórias precisam de um utilizador autenticado com papel; incluí-lo é uma decisão da equipa a registar no [scrum-log](scrum/scrum-log.pt.md).
- As dependências resultam dos dados que cada história precisa (uma subscrição precisa de uma oferta, uma oferta de um catálogo e de um período, uma entrega de uma subscrição). A S1-US5 depende também da S1-US6 porque os saldos usam as quantidades entregues (a confirmar com o cliente).
- Pontos em aberto a validar com o cliente: se as notificações da S1-US2 são por e-mail, na aplicação ou ambas; formas de pagamento e regras de fracionamento; como se define "saldo transitado"; as fórmulas exatas dos KPIs.

Integração US1 e US3: ver os [critérios de aceitação do catálogo e contrato de produto/API](us1-us3-contract.pt.md). US1 implementada; integração US3 e validação do cliente pendentes.

US6: ver [contrato de entregas](us6-delivery-contract.pt.md) para critérios SRS, alocações US4, registo imutável, resoluções pendentes e integração US5/US7. Regras financeiras ainda por confirmar.

Fórmulas e verificação US7: [contrato KPI](us7-kpi-contract.pt.md). FR-55 trata sustentabilidade e não é a fonte direta destes indicadores de gestão.
