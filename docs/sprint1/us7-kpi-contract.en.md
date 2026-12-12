# US7: management KPIs

[Português](us7-kpi-contract.pt.md)

Owner: Bendik Halstensen. Implemented 12 December 2026 on branch `US7`, based on `origin/US3` (which includes US1–US6). No merge of the separate account fix is part of this work. Formula choices below are analyst assumptions pending client confirmation, not evidence of approval.

## Scope and traceability

The [assignment](../assignment/engreq_tp2_2026_27_sprint1.pdf), section 1.3 US7, requires delivered value per producer/delivery/period and average subscribed value per co-producer/delivery/period. The [planning](scrum/03_12/planning-meeting-agenda.en.md), question 6.7, leaves formulas unanswered. This is the committed MVI2 increment: it uses the data of subscriptions and deliveries without blocking the core transaction flow.

The [SRS](../srs/latex/amaply-srs.tex) provides FR-19 (agreed prices/units), FR-24 (subscription commitments), FR-28 (delivery totals), FR-38 (expected vs actual), DR-02–04 (commitment, actual and compatible units), LOC-03/05/06 (regional formatting, currencies, units), NFR-S-04 (authorised AMAP/role) and NFR-U-03 (360 px). FR-55 concerns sustainability indicators and does not specify these operational/financial KPIs; the earlier backlog mapping is only partial. No sustainability metrics are implemented or invented here.

## Acceptance criteria and formulas (`sprint1-v1`)

| Criterion | Implemented rule / reason |
|---|---|
| Actual delivered value | Sum of actual recorded quantity × the agreed unit price in each immutable US6 snapshot. Round each line half-up to cents using the shared US4/US5 money helper, then sum. Never read current catalogue prices. |
| Subscribed value | Sum of expected quantity × agreed unit price from active US4 allocations, with the same per-line rounding. Includes the selected period's future commitments, not just deliveries up to today. |
| Average per co-producer | Subscribed value in the group divided by the number of distinct co-producer IDs with active allocations in that group, rounded half-up to cents. One person is counted once even across several products/producers/dates. It is not divided by all registered members. |
| Per delivery | Delivery identity is date plus collection point within the selected period. Separate rows per currency. Producer/delivery rows additionally group by producer. This identity is an assumption because the current upstream contract has no delivery-event ID. |
| Per period/producer | Return period totals, per-date/point totals, per-producer period totals and per-producer/date/point totals. Each row exposes values, distinct-member denominator and allocation coverage. |
| Missing vs zero | Missing records contribute no measured delivered value and are counted as unrecorded active allocations. A recorded zero counts as recorded. A zero total is not evidence that every delivery is complete; coverage is shown alongside it. |
| No subscriptions | No rows for a wholly empty period. If only historical delivery records remain, show their delivered value with member count zero and average null, displayed as not applicable. |
| Cancellation/history | Subscribed totals use active allocations only; delivered totals preserve recorded history even if its source was later cancelled. This policy is explicit and needs client agreement. |
| Currency | Group separately by currency. Never combine currencies or add physical quantities in incompatible units. The upstream sprint contract currently creates EUR prices; the calculator also tests separate currency buckets. |
| Permissions/read-only | Coordinator only; verify the selected period belongs to the active AMAP and scope all source reads accordingly. Producer-name lookups are scoped to that AMAP. No settlement calculation, payment, credit or database write is triggered. |
| Presentation | English/Portuguese interface, localised money/date display, visible formulas/coverage, period selector, refresh and mobile layout. |

Example: three commitments of 2.5 kg at EUR 2.35 each total EUR 17.64 (three rounded EUR 5.88 lines). With two distinct co-producers the average is EUR 8.82. Actual deliveries of 3.125 kg and zero yield EUR 7.34; the third missing record remains unrecorded. This avoids inferring delivery or changing financial obligations from absent records.

These are measurement formulas, not US5 billing rules. No carried balances, refunds, credits, settlements or platform fees enter these KPIs. Exact denominator, cancellation policy, valuation, delivery identity and rounding remain client-validation questions. Coordinator access uses the existing `user.amap_id`/role boundary, so the separate account-context fix can integrate without changing KPI formulas.

## API and implementation

`GET /api/kpis?period_id=<id>` requires coordinator permission. Period ID is required (422 if missing); malformed/foreign/missing periods return 404 `period_not_found`; invalid source data returns 422 `invalid_kpi_data`; no login is 401 and wrong role is 403.

Response: `period_id`, `period_name`, `formula_version: "sprint1-v1"`, and four arrays: `summary`, `deliveries`, `producers`, `producer_deliveries`. Each row includes:

```json
{
  "currency": "EUR",
  "subscribed_value": "5.88",
  "delivered_value": "7.34",
  "average_subscribed_value": "5.88",
  "coproducer_count": 1,
  "allocation_count": 1,
  "recorded_count": 1,
  "unrecorded_count": 0
}
```

Delivery rows add `delivery_date`/`collection_point`; producer rows add `producer_id`/`producer_name`; combined rows include both. Monetary values are decimal strings, with null only for an undefined average. Producer IDs are the fallback when no authorised user-name record exists. Stable source IDs and immutable source snapshots are prerequisites; invalid data fails explicitly rather than being silently omitted.

Pure calculation: `app/backend/amaply_api/kpi_calc.py`. Source collections: `subscription_allocations` and `deliveries`; period lookup is reused from US2. Frontend types: `frontend/src/lib/kpis.ts`; page: `frontend/src/pages/Kpis.tsx`. The implementation reads an entire selected period in memory; no production load target or pagination claim is made.

## Verification and Atlas configuration

On 12 December 2026 the full backend suite passed (155 tests), and the TypeScript/Vite production build passed. KPI tests cover exact calculations, rounding, distinct denominators, missing/zero, empty/historical-only data, producers/locations/currencies, invalid inputs, access controls and AMAP isolation.

The real Atlas flow also passed in the isolated database `amaply_bendik_test`: real login → US1 image/simple/composite creation → US2 period → US3 price snapshot → catalogue price edit → US4 subscription → US6 delivery and repeat → US7 values/access checks. The agreed price remained EUR 2.35 after editing the catalogue to EUR 9.99; subscribed value was EUR 5.88 and recorded delivered value EUR 7.34. US1/US6 needed no Atlas-specific code changes. Credentials remain exclusively in the ignored backend `.env` and are not documented or committed.

Browser verification used the actual Atlas-backed API and login, checked expected values, EN/PT and a 360 px viewport with no page errors. Evidence: [desktop EN](screenshots/us7-atlas.en.png), [mobile PT](screenshots/us7-atlas-mobile.pt.png), [activity diagram](../../artefacts/sprint1/activity-kpis.en.mmd). These show temporary verification data, not real members. Only the run's own uniquely tagged documents/image were removed afterward; the database and indexes remain. No shared application database was seeded or cleared.

Reproduce deliberately (not ordinary test collection): in `app/backend`, install `requirements-dev.txt`, set local `.env` to the isolated database, then run `python tests/atlas_bendik.py`. Add `--browser` with Vite running on 5173, Chromium installed and port 8000 free. The script refuses other database names and cleans up its own fixtures in `finally`. Normal checks: `python -m pytest -q` from backend; `npm run build` from frontend. Performance/load, representative-user usability, production hosting and integration of the separate account branch are outside this verification.
