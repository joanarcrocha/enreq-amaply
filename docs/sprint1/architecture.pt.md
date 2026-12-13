# Arquitetura e modelos (Sprint 1)

[English](architecture.en.md)

Exigido pelo enunciado: relatório ponto 2 (diagrama de componentes e modelo de domínio) e ponto 3 (diagramas de atividade, ou similar, dos processos modelados, incluindo autorizações e notificações). Os ficheiros-fonte dos diagramas ficam em `artefacts/sprint1/`; os diagramas do SRS em [docs/srs/diagrams](../srs/diagrams) podem servir de ponto de partida, por exemplo o domínio do cabaz sazonal e os estados da subscrição, mas têm de ser adaptados ao âmbito do Sprint 1.

## Checklist

| Artefacto | Ficheiro-fonte | Estado | Notas |
|---|---|---|---|
| Diagrama de componentes | `artefacts/sprint1/components.*` | Por fazer | Depende de [tech-stack](tech-stack.pt.md) |
| Modelo de domínio | `artefacts/sprint1/domain.*` | Por fazer | Reutilizar e reduzir o modelo de domínio do SRS |
| Atividade: definir catálogo (S1-US1) | `artefacts/sprint1/activity-catalogue.*` | Por fazer | Incluir autorização por papel |
| Atividade: definir período e notificar produtores (S1-US2) | `artefacts/sprint1/activity-period.*` | Por fazer | Incluir notificação |
| Atividade: criar oferta (S1-US3) | `artefacts/sprint1/activity-offer.*` | Por fazer | |
| Atividade: subscrever (S1-US4) | `artefacts/sprint1/activity-subscription.*` | Por fazer | Escolha de pagamento e fracionamento |
| Atividade: calcular valores (S1-US5) | `artefacts/sprint1/activity-settlement.*` | Por fazer | Saldos transitados |
| Atividade: registar entrega (S1-US6) | `artefacts/sprint1/activity-delivery.pt.mmd` | Rascunho implementado | Ajustes, permissões e repetição de notificações; [contrato](us6-delivery-contract.pt.md) |
| Atividade: KPIs (S1-US7) | `artefacts/sprint1/activity-kpis.pt.mmd` | Implementado | Autorização, grupos, médias e cobertura |
| Esboço da API REST (recursos, verbos) | `artefacts/sprint1/api.*` | Por fazer | O enunciado exige design REST |

## Matriz de autorizações (a preencher)

| Ação | Produtor | Co-produtor | Gestor da AMAP |
|---|---|---|---|
| A definir | | | |
