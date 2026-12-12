# US6: registo de entregas e integração US4/US5/US7

[English](us6-delivery-contract.en.md)

Implementado por Bendik no ramo `US6`, 8 de dezembro de 2026. US4 continua um stub. Esta fronteira é uma proposta para integração, não um acordo com Rodrigo nem aprovação do cliente. A revisão de papéis/AMAP pertence a outro programador.

## Requisitos e critérios de aceitação

Fontes: [enunciado](../assignment/engreq_tp2_2026_27_sprint1.pdf), secção 1.3 US6; [SRS](../srs/latex/amaply-srs.tex), FR-28/29, FR-35–38, DR-02–04/07, UI-15, NFR-S-04/S-05, NFR-U-03, NFR-P-03, LOC-01/03/06/08. A questão 6.6 do [planeamento](scrum/03_12/planning-meeting-agenda.pt.md) deixa em aberto o tratamento financeiro dos excedentes.

| Critério | Comportamento implementado | Rastreabilidade |
|---|---|---|
| Preparação | Alocações ativas e totais por período, oferta, data, ponto, produto e unidade compatível. Filtros de data/período. | FR-28/29, DR-04; agrupamento proposto. |
| Quantidades reais | Zero, parcial, igual ou superior; decimais. Não altera quantidade subscrita. Não registado é null, distinto de zero. | US6; FR-38, DR-02/03, UI-15. |
| Resolução | Escolha de substituição, reembolso ou crédito para faltas; substituto do mesmo produtor/AMAP. Resolução pendente. | FR-35/36, DR-07. Escolha obrigatória ao registar é decisão de desenho. |
| Fronteira financeira | Sem cobrança extra, reembolso, lançamento de crédito ou liquidação automáticos. Escolher não significa concluir. | DR-07 e questão 6.6; estado pendente proposto. |
| Autorização | Exige produtor; consulta/escrita filtradas por produtor e AMAP autenticados. Cliente não define compromisso, preço ou proprietário. | NFR-S-04. |
| Integridade | Um registo imutável por alocação; repetir pedido igual é seguro; valores diferentes posteriores devolvem 409. Guarda autor, instante UTC e snapshot do compromisso/preço. | Desenho de auditoria derivado de NFR-S-05. Correções precisam de futuro fluxo explícito. |
| Comunicação | Notificação interna ao co-produtor com chave traduzida e resolução. ID/fila persistidos na entrega; repetições sem duplicação a cada 30 segundos. | FR-37, NFR-P-03, LOC-08. Meta de cinco minutos não comprovada sob falhas/carga. |
| Interface | Inglês/português, formatos regionais e unidades explícitas; verificação a 360 px. | NFR-U-03, LOC-01/03/06. Sem testes com utilizadores representativos ou carga. |

## O que US4 de Rodrigo deve fornecer

Publicar um documento por subscrição/produto/data/ponto na coleção `subscription_allocations`. Não criar endpoint de produtor para fabricar compromissos. IDs são strings globalmente únicas, datas ISO e quantidades/valores strings decimais. Preço acordado vem do snapshot da oferta/subscrição, nunca do catálogo atual.

```json
{
  "_id": "allocation-unique-id",
  "amap_id": "amap-porto",
  "producer_id": "producer-user-id",
  "coproducer_id": "coproducer-user-id",
  "coproducer_name": "Member name",
  "subscription_id": "subscription-id",
  "offer_id": "offer-id",
  "period_id": "period-id",
  "product_id": "product-id",
  "product_name": "Carrots",
  "delivery_date": "2026-12-01",
  "collection_point": "Porto collection point",
  "unit": "kg",
  "expected_quantity": "2.5",
  "agreed_unit_price": { "amount": "2.35", "currency": "EUR" },
  "status": "active"
}
```

Validador canónico: `Allocation` em `app/backend/amaply_api/delivery_models.py`, que transforma `_id` Mongo em `id` da API. Unidades, EUR e preços com duas casas seguem US1. Quantidade não negativa, até 12 algarismos totais/3 casas decimais. Expõe apenas nome/ID necessários do membro, sem contactos adicionais.

US4 valida propriedade, participação ativa, disponibilidade, datas e pontos antes de publicar. Campos do compromisso ficam imutáveis após entrega; alterações/cancelamentos preservam histórico. `status: "cancelled"` exclui preparação e novos registos; repetição igual de entrega já guardada continua permitida. A coordenação atómica entre cancelamento e registo simultâneo não foi implementada: resolver antes de produção concorrente.

## API

`GET /api/deliveries?delivery_date=2026-12-01&period_id=period-id`: `{ "items": [{ "allocation": Allocation, "record": null | DeliveryRecord }], "totals": [...] }`. Filtros opcionais; sem alocações devolve vazio, não subscrições inventadas. Sem paginação neste sprint.

`PUT /api/deliveries/{allocation_id}` regista uma vez:

```json
{
  "actual_quantity": "1.25",
  "resolution": { "kind": "credit", "replacement_product_id": null },
  "note": "Reduced harvest"
}
```

Resolução obrigatória só quando real < previsto; caso contrário null. Tipos `credit`, `refund`, `replacement`; apenas substituição exige `replacement_product_id` do mesmo produtor/AMAP. Nota opcional, sem espaços nas extremidades, máximo 1000 caracteres. Sem conversão de unidades: usa a unidade subscrita. Data vem do compromisso; não se inventou restrição adicional ao dia de registo.

Primeiro registo: 201; repetição igual: 200; valores diferentes posteriores: 409 `delivery_already_recorded`; alocação inexistente/externa/inativa: 404 `allocation_not_found`; dados/resolução inválidos: 422; sem autenticação: 401; papel incorreto: 403. Campos desconhecidos, incluindo quantidade prevista/propriedade, proibidos. Validação FastAPI usa array detail; erros de domínio usam código detail. A interface traduz códigos e usa mensagem genérica traduzida para restantes erros.

Documento `deliveries` imutável usa ID da alocação como `_id`. Guarda snapshot completo, real/diferença, resolução pendente, nota, autor/instante e pedido original para deduplicação. Só metadados da fila são atualizados. A API omite pedido interno e ID de notificação. `notification_pending` permite repetição segura na interface; lifespan normal executa worker a cada 30 segundos. ObjectId estável e `$setOnInsert` evitam duplicados após repetir/reiniciar. Entrega e intenção de notificar persistem num só documento. Worker não executa operações financeiras.

## Integração US5 e US7

Usar snapshots imutáveis `deliveries`, ligados por alocação/subscrição/oferta/período/produto/membro/produtor/AMAP. Quantidades decimais com unidade; `agreed_unit_price` preserva valor/moeda. Ausência de registo não é zero. `delta_quantity` é real menos previsto, não dívida monetária. Resolução pendente não foi paga/creditada/substituída. Tratamento monetário e fórmulas KPI exigem cliente. Autorização de leitura US5/US7 pertence às respetivas histórias; API de produtor US6 não dá acesso a coordenadores.

## Verificação e evidência

Verificado em 8 de dezembro de 2026: 47 testes backend passaram (incluindo regressão US1), build TypeScript/Vite passou e teste de browser US6 passou sem erros de página. Usam dados isolados em memória, não Atlas real.

- Backend: instalar `requirements-dev.txt` e executar `python -m pytest -q` em `app/backend`. Testes em memória compatível com Mongo: decimais, zero/ausência, ajustes, resoluções, repetição, isolamento, filtros/totais, falha/repetição da notificação. Sem integração Atlas/MongoDB real.
- Frontend: `npm run build` em `app/frontend`.
- Browser: iniciar Vite, instalar Chromium (`python -m playwright install chromium`), executar `python tests/browser_deliveries.py` em `app/backend`. Rotas reais com base temporária/identidade de teste e fixtures US4, sem dados partilhados. Verifica zero/reembolso, excedente, recarregar, ausência de registo, filtro, idiomas, 360 px e erros de página.
- [Desktop EN](screenshots/us6-desktop.en.png), [móvel PT](screenshots/us6-mobile.pt.png), [diagrama](../../artefacts/sprint1/activity-delivery.pt.mmd). Capturas com subscrições sintéticas; integração US4 real pendente.

Não se inserem dados automaticamente na base partilhada. O teste de browser permite demonstração isolada reproduzível. US6 mostra subscrições reais quando US4 publicar este contrato.

## Verificação Atlas posterior (12 de dezembro de 2026)

US1 e US6 passaram verificação Atlas real, incluindo preservação do preço acordado, registo de entrega e repetição segura, sem alterações de código específicas para Atlas. Substitui declarações anteriores de ausência de verificação real. Ver [registo US7](us7-kpi-contract.pt.md) para âmbito, comandos, limpeza e limitações. Credenciais locais e ignoradas.
