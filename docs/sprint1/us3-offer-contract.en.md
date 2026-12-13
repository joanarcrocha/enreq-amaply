# US3: product offer in a subscription period

[Português](us3-offer-contract.pt.md)

Owner: Joana Rocha. Written 12 December 2026 on top of branch `US5` (US1 and US6 by Bendik, US2, US4 and US5 by Rodrigo).

**Status: implemented on branch `US3`; not yet reviewed by Bendik or Rodrigo, nor validated with the client.** Everything marked *assumption* is a design choice made to deliver Sprint 1 and is listed in the open points at the end.

Story (assignment, section 1.3): as a Producer, I want to create the product offer within the subscription period defined by the AMAP management, choosing the delivery dates, the products from my catalogue, the payment methods and their instalments. Traceability: SRS FR-19, FR-20, FR-43 and FR-44.

## API (`/api/offers`)

| Method and path | Role | Purpose |
|---|---|---|
| `POST /api/offers` | producer | Create `{period_id, collection_point, items:[{product_id, product_version, unit_price?, delivery_dates[]}], payment_methods[], installment_options[], publish?}`. `201` |
| `POST /api/offers/{id}/publish` | producer (owner) | Publish a draft. `409 already_published` if it is already published |
| `GET /api/offers` | producer: own; coordinator: all of the AMAP | List, newest first; optional `?period_id=` |
| `GET /api/offers/{id}` | producer (owner), coordinator | One offer; `404 offer_not_found` if absent, from another producer or from another AMAP |

Errors (`{"detail": code}`): `404 period_not_found`, `409 period_closed`, `422 product_not_in_catalogue`, `409 stale_product`, `422 date_not_in_period`, `422 duplicate_date`, `422 duplicate_product`, `404 offer_not_found`, `409 already_published`. Field validation returns FastAPI's standard `422`.

## Rules and reasons

| Rule | Reason / source |
|---|---|
| The AMAP and the producer come from the authenticated user, never from the body. Products, periods and offers of another producer or AMAP are not found. | Skeleton rule (multi-AMAP) and NFR-S-04 |
| The period must belong to the AMAP and must not have ended. An offer can be created before the period starts. | Story: the offer is made "within the subscription period defined by the AMAP management". Creating it before the start lets co-producers see it in time. *Assumption* |
| Delivery dates are chosen per product and must be delivery dates of the period (US2). | Story ("choosing the delivery dates"); US4 rejects dates not offered for a product |
| Products are selected by `product_id` and `product_version`. A different version means the catalogue changed after the producer loaded it: `409 stale_product`, and the page reloads the catalogue. | US1 contract, "What Joana should implement in US3", points 1 and 2 |
| Each item keeps a snapshot of the product at offer time: name, unit, description, image, kind, components (with their names and versions) and the catalogue reference price. Later catalogue edits do not change the offer. A published offer cannot be edited. | US1 contract, point 3; FR-24 and DR-02 (agreed terms are kept) |
| The offer price (`unit_price`) starts with the catalogue reference price and the producer may change it. Composite prices are not summed. | US1 contract, point 4; planning question 6.5 is still open |
| `offer_type` is `seasonal_basket` when the product is composite or sold by the basket, otherwise `individual_product`. | FR-20 (two offer types). The mapping is an *assumption* |
| Payment methods: `mbway` and `transfer`. | FR-44: MB Way and transfer are Must; the SRS records that cash is not used. PayPal and Apple Pay (Could) are left out |
| Instalment options: whole numbers from 1 to 12, no repeats; the interface offers 1, 2, 3, 4, 6 and 12. | FR-43 (payment in instalments). The upper limit of 12 (monthly over a year) is an *assumption* |
| One collection point per offer. | US4 and US6 contracts need exactly one per allocation |
| `publish: false` saves a draft that US4 does not show; it is published later. Without the field the offer is published at once. | Lets the producer prepare the offer before co-producers see it. US4 shows only `status: "published"` |

## Offer document (collection `offers`)

The fields read by US4 follow exactly Rodrigo's proposal in the [US2, US4 and US5 contract](us2-us4-us5-contract.en.md), section "What US4 reads from the offer". The other fields are additions and do not change what US4 reads.

```jsonc
{
  "_id": "9f1c...",                       // text (uuid4): US4 builds "<offer_id>:<coproducer_id>"
  "amap_id": "amap-porto", "producer_id": "<users _id>", "producer_name": "Paulo Producer",
  "period_id": "<periods _id as text>", "period_name": "Winter 2027",
  "status": "published",                   // or "draft"
  "collection_point": "Porto, Rua das Flores 12",
  "items": [{
    "product_id": "<products _id>", "product_name": "Carrots", "unit": "kg",
    "unit_price": { "amount": "2.50", "currency": "EUR" },
    "delivery_dates": ["2027-01-15", "2027-01-29"],
    "offer_type": "individual_product",
    "product_version": 1, "description": "...", "image_path": "/api/catalogue-images/<sha256>.webp",
    "kind": "simple", "components": [], "reference_price": { "amount": "2.50", "currency": "EUR" }
  }],
  "payment_methods": ["mbway", "transfer"], "installment_options": [1, 3],
  "created_at": "2026-12-12T18:00:00+00:00", "published_at": "2026-12-12T18:00:00+00:00"
}
```

Difference from the proposal: the US4 tests use the payment methods `cash` and `platform`. US3 only creates `mbway` and `transfer` (FR-44). US4 accepts any method listed in the offer, so nothing breaks, and its interface already has labels for both.

## Interface

Page `Offers` (`frontend/src/pages/Offers.tsx`), producer only, EN/PT. The producer chooses an open period, writes the collection point, selects products from the catalogue (price prefilled with the reference price; all delivery dates of the period ticked), payment methods and instalment options, and then publishes or saves a draft. "My offers" lists the offers with their status and publishes drafts.

## Verification and limits

- 23 API tests (`tests/test_offers.py`), with the same in-memory database as the other stories, passed on 12 December 2026. One of them creates an offer through US3 and subscribes to it through Rodrigo's US4 (`total_amount` 7.10). The whole backend suite (144 tests) passed, as did the TypeScript/Vite build.
- Browser check on 12 December 2026 (Playwright, throwaway database, synthetic data, deleted afterwards): the producer created and published an offer; the co-producer saw it in US4 with the chosen prices and dates; 360 px in Portuguese with no horizontal scroll; no page errors. Evidence: [form EN](screenshots/us3-form.en.png), [mobile PT](screenshots/us3-mobile.pt.png), [offer read by US4](screenshots/us4-reads-us3.en.png). Activity diagram: [EN](../../artefacts/sprint1/activity-offer.en.mmd), [PT](../../artefacts/sprint1/activity-offer.pt.mmd).
- No live Atlas test of US3.
- Not covered: editing or withdrawing an offer, quantity available per delivery (FR-19 mentions it; US4 does not check limits), notifying co-producers when an offer is published, the instalment schedule (dates and amounts).

## Open points to confirm

| Point | Used for now | Who |
|---|---|---|
| Can an offer be created before the period starts, or only during it? | Allowed until the period ends | Client |
| Maximum number of instalments | 12 | Client |
| Seasonal basket or individual product: who decides? | Derived from the catalogue product | Client / Bendik |
| Quantity available per delivery (FR-19) | Not recorded | Client / Rodrigo (US4 would have to enforce it) |
| Price of a composite product (planning 6.5) | Producer sets it; reference price prefilled | Client |
| Can a published offer be edited or withdrawn after subscriptions exist? | No | Client |
