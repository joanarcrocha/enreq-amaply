# US2, US4 e US5: período de subscrição, subscrições e acerto de contas

[English](us2-us4-us5-contract.en.md)

Responsável: Rodrigo Monteiro. Escrito a 9 de dezembro de 2026 sobre a branch `BETA-US6` (US1 e US6 do Bendik).

**Estado: US2, US4 e US5 implementadas de acordo com os contratos abaixo; ainda não revistas pela Joana (US3) nem validadas com o cliente.** Tudo o que está marcado como *pressuposto* é uma escolha de desenho para entregar o Sprint 1 e está na lista de pontos em aberto no fim.

## US2: período de subscrição (`/api/periods`)

| Método e caminho | Papel | Objetivo |
|---|---|---|
| `POST /api/periods` | coordinator | Criar `{name, start_date, end_date, delivery_dates[]}`. Notifica todos os produtores da AMAP. `201` |
| `GET /api/periods` | qualquer papel | Períodos da AMAP de quem pede, do mais recente para o mais antigo |
| `GET /api/periods/{id}` | qualquer papel | Um período; `404` se não existir ou for de outra AMAP |

Regras: fim depois do início; pelo menos uma data de entrega; datas de entrega únicas e dentro do período (`422` caso contrário). A AMAP vem do utilizador autenticado, nunca do corpo do pedido. A notificação é `message_key: "period_opened"`, `params: {name}`, criada com `services.notifications.notify` e mostrada pelo sino que já existe. O período guarda quantos produtores foram notificados (`notified_producers`).

## US4: subscrição (`/api/subscriptions`)

| Método e caminho | Papel | Objetivo |
|---|---|---|
| `GET /api/subscriptions/available-offers` | co-producer | Ofertas da AMAP, com o período e se está aberto, e o id da subscrição de quem pede, se existir |
| `POST /api/subscriptions` | co-producer | Subscrever: `{offer_id, lines:[{product_id, deliveries:[{delivery_date, quantity}]}], payment:{method, installments}}`. `201` |
| `GET /api/subscriptions` | co-producer (as suas), coordinator (todas da AMAP) | Listar; `?period_id=` opcional |

Erros (`{"detail": código}`): `404 offer_not_found`, `404 period_not_found`, `409 period_not_open`, `409 period_closed`, `409 already_subscribed`, `422 product_not_in_offer`, `422 date_not_offered`, `422 duplicate_product`, `422 duplicate_date`, `422 payment_method_not_offered`, `422 installments_not_offered`, `422 offer_data_invalid`; a validação de campos (quantidade maior que 0, no máximo 3 casas decimais) devolve o `422` normal do FastAPI.

- Uma subscrição por oferta e co-produtor: o `_id` é `"<offer_id>:<coproducer_id>"`, por isso o próprio MongoDB rejeita duplicados, sem corrida.
- O preço unitário é **copiado da oferta** para a subscrição e para as alocações; alterações posteriores à oferta ou ao catálogo nunca mudam um compromisso.
- Dinheiro: strings decimais, aritmética `Decimal`, cada linha de entrega arredondada a cêntimos (meio para cima). O total é a soma das linhas arredondadas.
- Só se pode subscrever enquanto hoje estiver entre o início e o fim do período (UTC). *Pressuposto.*
- Ao guardar, publica-se também um documento por produto e data de entrega em `subscription_allocations`, exatamente o contrato do [documento da US6](us6-delivery-contract.pt.md) (modelo `Allocation`, `_id` = `"<subscription_id>:<product_id>:<delivery_date>"`). Um teste valida cada alocação guardada com o modelo do Bendik e outro regista uma entrega numa delas.
- Não há transação entre vários documentos no plano gratuito do Atlas. Insere-se primeiro a subscrição (a garantia de unicidade) e depois as alocações; se esta segunda inserção falhar, ambas são removidas à mão.

### O que a US4 lê da oferta (US3, Joana)

A US3 ainda não existe, por isso isto é o mínimo de que a US4 precisa e uma proposta para a Joana confirmar ou adaptar. Coleção `offers`:

```json
{
  "_id": "offer-id", "amap_id": "amap-porto", "producer_id": "producer-user-id", "period_id": "<_id de periods>",
  "status": "published", "collection_point": "Ponto de recolha do Porto",
  "items": [{ "product_id": "catalogue-product-id", "product_name": "Cenouras", "unit": "kg",
              "unit_price": { "amount": "2.50", "currency": "EUR" }, "delivery_dates": ["2027-01-15"] }],
  "payment_methods": ["mbway", "transfer"], "installment_options": [1, 2]
}
```

`unit` e `unit_price` têm de seguir os tipos `Unit` e `Price` da US1. `status` é `published` por omissão. Um ponto de recolha por oferta (*pressuposto*: o contrato das alocações precisa de exatamente um).

## US5: acerto de contas (`/api/billing`, só coordinator)

| Método e caminho | Objetivo |
|---|---|
| `GET /api/billing` | Última versão do acerto de cada período já calculado, do cálculo mais recente para o mais antigo |
| `POST /api/billing/settlements` | Calcular `{period_id, as_of?}` e guardar uma nova versão. `201`; `409 nothing_to_settle` se o período não tiver subscrições nem pagamentos |
| `GET /api/billing/settlements?period_id=` | Versões do período, da mais recente para a mais antiga |
| `GET /api/billing/parties` | Co-produtores e produtores da AMAP |
| `POST /api/billing/payments` | Registar `{party_id, period_id, amount, note?}`: dinheiro recebido de um co-produtor, ou pago a um produtor (decidido pelo papel da pessoa). Só acrescenta |
| `GET /api/billing/payments?period_id=` | Pagamentos do período |

Regras de cálculo (`settlement_calc.py`, funções puras) *(pressupostos, ver pontos em aberto)*:

1. **Valor cobrado** de uma linha de entrega: a quantidade entregue registada (US6) vezes o preço unitário acordado. Sem registo de entrega e com a data de entrega já passada (`as_of`, hoje por omissão) cobra-se a quantidade subscrita e a linha fica marcada `subscribed`. Uma entrega futura sem registo ainda não se cobra e conta como pendente. Um zero registado cobra zero.
2. **Saldo do co-produtor** = transitado + pago − cobrado. Positivo é crédito, negativo é dívida. **Valor a pagar** = max(0, −saldo).
3. **Saldo do produtor** = transitado + ganho − pago. **Valor a receber** = max(0, saldo). O produtor ganha o que os co-produtores pagam pelas entregas desse produtor.
4. **Transitado** = saldo final da mesma pessoa na última versão do período anterior mais próximo que foi calculado na AMAP. É a versão mínima da regra acordada no planeamento (saldo transitado, sem exceções).
5. Cada cálculo é uma **nova versão imutável** (`_id` = `"<period_id>:<version>"`), com quem e quando, a data `as_of` e o cálculo anterior que leu. As versões anteriores nunca se alteram (NFR-S-05).
6. A resolução de falta (reembolso, crédito, substituição) escolhida na US6 **não** é lançada automaticamente; uma falta só baixa o valor cobrado. O excesso cobra-se ao preço acordado.

## Pontos em aberto a confirmar

| Ponto | Usado para já | Quem |
|---|---|---|
| Formato do documento da oferta e um ponto de recolha por oferta | Proposta acima | Joana |
| Quem paga a quem: co-produtor à AMAP e AMAP ao produtor, ou diretamente (planning 6.3) | Os dois fluxos podem ser registados como pagamentos; a AMAP é intermediária | Cliente |
| Definição e liquidação do saldo transitado (planning 6.4) | Saldo final do período anterior calculado, como crédito ou dívida | Cliente |
| Cobrança pela quantidade entregue ou subscrita; excesso e falta (6.6) | Entregue quando registada, subscrita depois de passada a data | Cliente |
| Nenhuma história regista pagamentos | `POST /billing/payments` mínimo pelo gestor | Equipa |
| Podem existir períodos sobrepostos numa AMAP (6.8)? | Permitido, não verificado | Cliente |
| Subscrever só dentro das datas do período | Obrigatório | Cliente |
| Calendário das prestações (datas, percentagens) | Só se guarda o número de prestações; o acerto trabalha com totais | Cliente |

## Verificação e limites

- 16 testes unitários das regras de cálculo (`tests/test_settlement_calc.py`) foram executados a 9 de dezembro de 2026 e passaram.
- Os testes de API da US2, US4 e US5 (`test_periods.py`, `test_subscriptions.py`, `test_billing.py`, com `support_rodrigo.py`) usam a mesma base em memória isolada da US1 e US6 (`mongomock-motor`, `requirements-dev.txt`). Passam (`python -m pytest -q` em `app/backend`) e o build TypeScript das páginas novas também (`npm run build` em `app/frontend`). Fez-se ainda uma execução manual da cadeia completa (subscrição US4, entrega US6, cálculo e pagamento US5) com os três utilizadores de demonstração.
- Evidência: capturas de ecrã tiradas a 13 de dezembro de 2026 com os dados de demonstração (Playwright, dados sintéticos, sem utilizadores reais). US2: [formulário](screenshots/us2-form.pt.png), [período criado](screenshots/us2-created.pt.png), [aviso visto pelo produtor](screenshots/us2-notification.pt.png). US4: [formulário](screenshots/us4-form.pt.png), [subscrição guardada](screenshots/us4-saved.pt.png), [alocações vistas pelo produtor](screenshots/us4-deliveries.pt.png). US5: [cálculo](screenshots/us5-calculated.pt.png), [pagamento e recálculo](screenshots/us5-payment.pt.png). As mesmas capturas em inglês usam o sufixo `.en.png`. Diagramas de atividade: [US2](../../artefacts/sprint1/activity-period.pt.mmd), [US4](../../artefacts/sprint1/activity-subscription.pt.mmd), [US5](../../artefacts/sprint1/activity-settlement.pt.mmd).
- Sem teste em Atlas real. As escritas pai e filho não são transacionais (ver acima).
- Fora do âmbito: cancelar ou editar uma subscrição, datas das prestações, notificações ao co-produtor no acerto, KPIs.
