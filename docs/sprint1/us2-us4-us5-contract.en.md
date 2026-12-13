# US2, US4 and US5: subscription periods, subscriptions and settlement

[Português](us2-us4-us5-contract.pt.md)

Owner: Rodrigo Monteiro. Written 9 December 2026 on top of branch `BETA-US6` (US1 and US6 by Bendik).

**Status: US2, US4 and US5 implemented against the contracts below; not yet reviewed by Joana (US3) or validated with the client.** Everything marked *assumption* is a design choice made to deliver Sprint 1 and is listed in the open points at the end.

## US2: subscription period (`/api/periods`)

| Method and path | Role | Purpose |
|---|---|---|
| `POST /api/periods` | coordinator | Create `{name, start_date, end_date, delivery_dates[]}`. Notifies every producer of the AMAP. `201` |
| `GET /api/periods` | any role | Periods of the caller's AMAP, newest first |
| `GET /api/periods/{id}` | any role | One period; `404` if absent or from another AMAP |

Rules: end after start; at least one delivery date; delivery dates unique and inside the period (`422` otherwise). The AMAP comes from the authenticated user, never from the body. The notification is `message_key: "period_opened"`, `params: {name}`, created with `services.notifications.notify` and shown by the existing bell. The period stores how many producers were notified (`notified_producers`).

## US4: subscription (`/api/subscriptions`)

| Method and path | Role | Purpose |
|---|---|---|
| `GET /api/subscriptions/available-offers` | co-producer | Offers of the AMAP, with the period and whether it is open, and the id of the caller's subscription if any |
| `POST /api/subscriptions` | co-producer | Subscribe: `{offer_id, lines:[{product_id, deliveries:[{delivery_date, quantity}]}], payment:{method, installments}}`. `201` |
| `GET /api/subscriptions` | co-producer (own), coordinator (all of the AMAP) | List; optional `?period_id=` |

Errors (`{"detail": code}`): `404 offer_not_found`, `404 period_not_found`, `409 period_not_open`, `409 period_closed`, `409 already_subscribed`, `422 product_not_in_offer`, `422 date_not_offered`, `422 duplicate_product`, `422 duplicate_date`, `422 payment_method_not_offered`, `422 installments_not_offered`, `422 offer_data_invalid`; field validation (quantity greater than 0, at most 3 decimals) returns FastAPI's standard `422`.

- One subscription per offer and co-producer: its `_id` is `"<offer_id>:<coproducer_id>"`, so a duplicate is rejected by MongoDB itself, with no race.
- The unit price is **copied from the offer** into the subscription and the allocations; later offer or catalogue changes never alter a commitment.
- Money: decimal strings, `Decimal` arithmetic, each delivery line rounded half-up to cents. The total is the sum of the rounded lines.
- Subscribing is only possible while today is between the period's start and end date (UTC). *Assumption.*
- Saving also publishes one document per product and delivery date in `subscription_allocations`, exactly the contract of the [US6 document](us6-delivery-contract.en.md) (`Allocation` model, `_id` = `"<subscription_id>:<product_id>:<delivery_date>"`). A test validates every stored allocation with Bendik's model, and another records a delivery on one.
- There is no multi-document transaction on the free Atlas tier. The subscription is inserted first (the uniqueness guard), then the allocations; if that second insert fails, both are removed by hand.

### What US4 reads from the offer (US3, Joana)

US3 does not exist yet, so this is the minimum US4 needs and a proposal for Joana to confirm or adapt. Collection `offers`:

```json
{
  "_id": "offer-id", "amap_id": "amap-porto", "producer_id": "producer-user-id", "period_id": "<periods _id>",
  "status": "published", "collection_point": "Porto collection point",
  "items": [{ "product_id": "catalogue-product-id", "product_name": "Carrots", "unit": "kg",
              "unit_price": { "amount": "2.50", "currency": "EUR" }, "delivery_dates": ["2027-01-15"] }],
  "payment_methods": ["mbway", "transfer"], "installment_options": [1, 2]
}
```

`unit` and `unit_price` must follow US1's `Unit` and `Price` types. `status` defaults to `published` when absent. One collection point per offer (*assumption*: the allocation contract needs exactly one).

## US5: settlement (`/api/billing`, coordinator only)

| Method and path | Purpose |
|---|---|
| `GET /api/billing` | Latest version of the settlement of every period already settled, newest calculation first |
| `POST /api/billing/settlements` | Calculate `{period_id, as_of?}` and save a new version. `201`; `409 nothing_to_settle` if the period has no subscriptions or payments |
| `GET /api/billing/settlements?period_id=` | Versions of the period, newest first |
| `GET /api/billing/parties` | Co-producers and producers of the AMAP |
| `POST /api/billing/payments` | Record `{party_id, period_id, amount, note?}`: money received from a co-producer, or paid out to a producer (decided by the person's role). Append-only |
| `GET /api/billing/payments?period_id=` | Payments of the period |

Calculation rules (`settlement_calc.py`, pure functions) *(assumptions, see open points)*:

1. **Charged amount** of a delivery line: the recorded delivered quantity (US6) times the agreed unit price. With no delivery record and a delivery date that has passed (`as_of`, today by default) the subscribed quantity is charged and the line is marked `subscribed`. A future delivery without a record is not charged yet and is counted as pending. A recorded zero is charged zero.
2. **Co-producer** balance = carried in + paid − charged. Positive is credit, negative is debt. **Amount payable** = max(0, −balance).
3. **Producer** balance = carried in + earned − paid out. **Amount receivable** = max(0, balance). A producer earns what the co-producers are charged for that producer's deliveries.
4. **Carried in** = closing balance of the same person in the latest version of the closest earlier settled period of the AMAP. This is the minimal version of the rule agreed at planning (carried balance, no exceptions).
5. Every calculation is a **new immutable version** (`_id` = `"<period_id>:<version>"`), with who and when, the `as_of` date and the previous settlement it read. Earlier versions are never changed (NFR-S-05).
6. A shortage resolution (refund, credit, replacement) chosen in US6 is **not** posted automatically; a shortage simply lowers the charged amount. Surplus is charged at the agreed price.

## Open points to confirm

| Point | Used for now | Who |
|---|---|---|
| Offer document shape and one collection point per offer | Proposal above | Joana |
| Who pays whom: co-producer to the AMAP and the AMAP to the producer, or directly (planning 6.3) | Both flows can be recorded as payments; the AMAP is the intermediary | Client |
| Definition and settlement of carried balance (planning 6.4) | Closing balance of the previous settled period, as credit or debt | Client |
| Charge on delivered or subscribed quantity; surplus and shortage (6.6) | Delivered when recorded, subscribed once the date has passed | Client |
| Payments are not recorded by any story | Minimal `POST /billing/payments` by the manager | Team |
| Can periods overlap in an AMAP (6.8)? | Allowed, not checked | Client |
| Subscribing only inside the period dates | Enforced | Client |
| Instalment schedule (dates, percentages) | Only the number of instalments is stored; the settlement works on totals | Client |

## Verification and limits

- 16 unit tests of the settlement rules (`tests/test_settlement_calc.py`) were run on 9 December 2026 and passed.
- API tests for US2, US4 and US5 (`test_periods.py`, `test_subscriptions.py`, `test_billing.py`, with `support_rodrigo.py`) use the same isolated in-memory database as US1 and US6 (`mongomock-motor`, `requirements-dev.txt`). They pass (`python -m pytest -q` in `app/backend`) and the TypeScript build of the new pages passes (`npm run build` in `app/frontend`). A manual run of the whole chain (US4 subscription, US6 delivery, US5 settlement and payment) was also done with the three demo users.
- Evidence: screenshots taken on 13 December 2026 with the demo data (Playwright, synthetic data, no real users). US2: [form](screenshots/us2-form.en.png), [period created](screenshots/us2-created.en.png), [notice seen by the producer](screenshots/us2-notification.en.png). US4: [form](screenshots/us4-form.en.png), [subscription saved](screenshots/us4-saved.en.png), [allocations seen by the producer](screenshots/us4-deliveries.en.png). US5: [calculation](screenshots/us5-calculated.en.png), [payment and recalculation](screenshots/us5-payment.en.png). The same screenshots in Portuguese use the suffix `.pt.png`. Activity diagrams: [US2](../../artefacts/sprint1/activity-period.en.mmd), [US4](../../artefacts/sprint1/activity-subscription.en.mmd), [US5](../../artefacts/sprint1/activity-settlement.en.mmd).
- No live Atlas test. Parent and child writes are not transactional (see above).
- Not covered: cancelling a subscription, editing one, instalment dates, notifications to the co-producer on settlement, KPIs.
