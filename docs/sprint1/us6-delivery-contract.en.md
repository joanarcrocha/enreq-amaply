# US6: delivery recording and US4/US5/US7 integration

[Português](us6-delivery-contract.pt.md)

Implemented by Bendik on branch `US6`, 8 December 2026. US4 is still a stub. This document defines the proposed integration boundary; it does not claim agreement with Rodrigo or client approval of analyst decisions. The account-role/AMAP revision remains another developer's responsibility.

## Requirements and acceptance criteria

Sources: [assignment](../assignment/engreq_tp2_2026_27_sprint1.pdf), section 1.3 US6; [SRS](../srs/latex/amaply-srs.tex), FR-28/FR-29, FR-35–FR-38, DR-02–DR-04, DR-07, UI-15, NFR-S-04/S-05, NFR-U-03, NFR-P-03 and LOC-01/03/06/08. [Planning](scrum/03_12/planning-meeting-agenda.en.md) question 6.6 leaves the financial treatment of excess delivery open.

| Criterion | Implemented behavior | Trace |
|---|---|---|
| Preparation | List active subscribed allocations and totals per period, offer, date, collection point, product and compatible unit. Filter by date/period. | FR-28/29, DR-04; grouping is a design choice. |
| Actual quantities | Record zero, partial, equal or higher actual quantities, with decimal precision. Never overwrite the subscription's expected quantity. Unrecorded is null, distinct from zero. | Assignment US6; FR-38, DR-02/03, UI-15. |
| Shortage resolution | Require producer choice of replacement, refund or credit for a shortage; validate replacement against the producer's catalogue/AMAP. Keep resolution pending. | FR-35/36, DR-07. Mandatory choice during recording is a design decision. |
| Financial boundary | No automatic extra charge, refund, credit posting or financial settlement. A chosen resolution is not completion. | DR-07, planning 6.6; pending resolution state is an analyst design. |
| Authorisation | Producer permission required; filter reads and writes by authenticated producer and authorised AMAP. Client cannot set expected quantities, price or ownership. | NFR-S-04; integrates with existing authentication. |
| Integrity | One immutable delivery per allocation; repeat identical requests safely; reject different subsequent values with 409. Save recorder, UTC timestamp and original commitment/price snapshot. | Derived audit design supporting NFR-S-05. Corrections need a future explicit amendment workflow. |
| Communication | Notify the affected co-producer in-app, with a translated key indicating the resolution when relevant. Notification ID/outbox stored with delivery; deduplicated retries every 30 seconds. | FR-37, NFR-P-03, LOC-08. Five-minute delivery under outages/load is not proven. |
| Interface | English/Portuguese forms, regional number/date display and explicit units; tested at 360 px. | NFR-U-03, LOC-01/03/06. Representative-user usability and performance targets untested. |

## What Rodrigo's US4 must supply

Publish one document per committed subscription/product/delivery-date/collection-point allocation in MongoDB `subscription_allocations`. Do not expose a producer endpoint to fabricate commitments. IDs are globally unique strings; dates are ISO date strings and quantities/amounts decimal strings. Agreed price comes from the offer/subscription snapshot, never the current catalogue price.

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

`Allocation` in `app/backend/amaply_api/delivery_models.py` is the canonical validator. It maps Mongo `_id` to API `id`. Supported units and EUR/two-place prices match US1. Quantity is nonnegative, maximum 12 total digits/3 decimal places. Only necessary member name/ID is exposed to the producer; no email/contact data is added.

US4 must validate ownership, active membership, offer availability, dates and collection points before publishing. Committed allocation fields must be immutable once delivered; change/cancellation workflows must preserve historical records. Cancelled allocations (`status: "cancelled"`) are excluded from preparation and cannot receive new records. Identical retries of an already saved record remain allowed. Atomic coordination of cancellation against simultaneous recording is not implemented; settle this integration before concurrent production use.

## API

`GET /api/deliveries?delivery_date=2026-12-01&period_id=period-id` returns `{ "items": [{ "allocation": Allocation, "record": null | DeliveryRecord }], "totals": [...] }`. Filters are optional. No allocations means an empty response, not invented sample subscriptions. List responses have no pagination in this sprint.

`PUT /api/deliveries/{allocation_id}` records once:

```json
{
  "actual_quantity": "1.25",
  "resolution": { "kind": "credit", "replacement_product_id": null },
  "note": "Reduced harvest"
}
```

Resolution is required only when actual < expected. For equal/surplus deliveries it must be null. Kinds: `credit`, `refund`, `replacement`; only replacement requires `replacement_product_id` (same producer/AMAP catalogue). Note is optional, trimmed and at most 1000 characters. No unit conversion is performed; actual quantities use the subscribed unit. Delivery date is taken from the commitment; no additional restriction on recording day was invented.

First successful save: 201. Identical retry: 200. Conflicting saved values: 409 `delivery_already_recorded`. Missing/foreign/inactive allocation: 404 `allocation_not_found`. Invalid fields or resolution: 422. Unauthenticated: 401; wrong role: 403. Unknown input fields, including expected quantity and ownership, are forbidden. FastAPI validation errors use its standard detail array; domain errors use a detail code. The frontend translates domain codes and provides a generic translated fallback.

The immutable `deliveries` document uses the allocation ID as `_id`, contains the full agreed source snapshot, actual/delta quantities, pending resolution, note, recorder and timestamp, plus the original request for deduplication. Only outbox metadata is updated after recording. API records omit the internal request and notification ID. Notification state is `notification_pending`; the UI offers a safe retry and the normal application lifespan also runs a 30-second outbox worker. A stable ObjectId and `$setOnInsert` prevent duplicate notifications on retries/restarts. Delivery and outbox intent persist in one document; no financial operation is executed by the worker.

## Handoff to US5 and US7

Use the immutable `deliveries` snapshots, linked by allocation/subscription/offer/period/product/member/producer/AMAP. Quantities are decimal strings with an explicit unit; `agreed_unit_price` preserves money/currency. Do not equate missing records with zero. `delta_quantity` is actual minus expected, not a financial debt. Resolution `pending` means chosen, not paid/credited/replaced. Client confirmation is still required for monetary treatment of surplus/shortage and exact KPI formulas. US5/US7 read authorisation is their responsibility; the producer-facing US6 endpoint does not grant coordinator access.

## Verification and evidence

Verified on 8 December 2026: 47 backend tests passed (including US1 regression tests), TypeScript/Vite production build passed, and the US6 browser check passed with no page errors. These results use isolated in-memory data, not live Atlas.

- Backend: `cd app/backend`, install `requirements-dev.txt`, run `python -m pytest -q`. Includes isolated Mongo-compatible tests for decimal precision, zero vs missing, positive/negative adjustments, all resolutions, duplicate submissions, access isolation, filters/totals and notification failure/retry. No live Atlas/MongoDB integration has been run.
- Frontend: `npm run build` in `app/frontend`.
- Browser: start Vite, install Chromium (`python -m playwright install chromium`), then run `python tests/browser_deliveries.py` from `app/backend`. Uses real delivery routes with a temporary in-memory database/test identity and US4 fixtures, never shared data. Checks recording zero/refund and surplus, reload, unrecorded state, date filters, EN/PT, 360 px and browser errors.
- [Desktop EN](screenshots/us6-desktop.en.png), [mobile PT](screenshots/us6-mobile.pt.png), [activity diagram](../../artefacts/sprint1/activity-delivery.en.mmd). Screenshots show synthetic subscription fixtures; live US4 integration remains pending.

No shared database is seeded automatically. Run the browser check for a reproducible isolated demonstration. US6 can show real subscriptions once US4 publishes the contract above.

## Live Atlas follow-up (12 December 2026)

US1 and US6 passed the real Atlas verification, including agreed-price preservation, delivery recording and repeat safety, without Atlas-specific code fixes. This supersedes earlier statements that no live verification had been run. See the [US7 verification record](us7-kpi-contract.en.md) for scope, reproducible commands, cleanup and remaining limits. Credentials remain local and ignored.
