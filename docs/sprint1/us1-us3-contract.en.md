# US1 catalogue: acceptance criteria and US3 integration contract

[Português](us1-us3-contract.pt.md)

Date: 7 December 2026. US1 owner: Bendik Halstensen. Consumer: Joana Rocha (US3).

**Status: US1 implemented on branch `US1`; integration review with Joana/client remains pending.** The implemented contract section takes precedence; the original proposal below is retained for its traceability and open business questions. Prepared at Bendik's request. Authentication, multiple roles and multiple AMAP memberships are being handled by another developer; this contract does not prescribe their implementation.

## Implemented US1 contract (7 December 2026)

This section records the implementation on branch `US1` and supersedes conflicting proposals below. It does not record client approval or Joana's agreement. US3 remains unimplemented; snapshot creation and stale selection handling in US3 remain Joana's work.

- Product JSON follows the example below. Supported units: `kg`, `g`, `l`, `ml`, `unit`, `basket`. Currency: EUR; nonnegative reference prices with up to 2 decimal places and 12 total digits. These are documented Sprint 1 implementation choices pending business validation, not newly confirmed stakeholder requirements.
- Names/descriptions are required, trimmed Unicode text, limited to 120/1000 characters. Money and quantities are serialized as decimal strings. Component quantities are optional, otherwise positive with up to 3 decimal places and 12 total digits.
- Simple products have no components. Composites may be empty (variable basket) or reference simple products belonging to the same producer and AMAP. Nested composites, duplicate references and incompatible units are rejected. Components remain independently selectable. Reference prices are entered explicitly, never summed automatically.
- `POST /api/catalogue/images` accepts raw JPEG/PNG/WebP bytes, up to 5 MB and 20 megapixels. The API validates/re-encodes to WebP without source metadata and returns `201 {"image_path":"/api/catalogue-images/<sha256>.webp"}`. The public GET image endpoint serves only hash-named WebP files with an explicit media type. Files live under `app/backend/assets/products/` in the repository checkout. Uploading creates local files; it does not commit or push images to GitHub. Include the relevant assets in a subsequent data/demo commit when sharing them; the directory must persist across deployments.
- `GET /api/catalogue` returns `200 {"items":[Product]}`, sorted by name, without pagination for this sprint. `POST` returns `201 Product`; `GET /{id}` and `PATCH /{id}` return `200 Product`. All catalogue and upload actions require producer permission. Image downloads are public. Every database read/update uses the authenticated producer and AMAP scope.
- PATCH accepts a partial set of editable fields plus mandatory integer `expected_version`. A stale/missing version returns `409 stale_product`. The server validates the merged result and atomically matches/increments the version. A simple product already referenced by a composite cannot change kind or unit (`409 component_in_use`). No deletion endpoint is implemented.
- Ownership/system fields cannot be supplied as product input. Missing/foreign records return 404. Invalid input returns 422; uploads over the size limit return 413. Domain errors use FastAPI's `{"detail":"code"}`; automatic request validation uses its standard detail array. The interface translates domain codes and provides a generic translated fallback for field validation/network errors.
- Authentication model changes remain with the other developer. `scope(user)` in the catalogue router currently consumes the existing authenticated `id` and `amap_id`; adapt that boundary to the revised active-AMAP context during integration.
- US3 should use the exported frontend types in `app/frontend/src/lib/catalogue.ts` and backend response models in `catalogue_models.py`. Continue to validate selected IDs, versions, ownership and effective component definitions on the server and store offer snapshots. No catalogue edit automatically changes offers, prices or subscriptions; US3 must preserve this boundary.

### Verification and limitations

Verified on 7 December 2026: 20 backend tests passed; the TypeScript/Vite production build passed; the browser check passed simple/composite creation, photo upload, editing, reload persistence, language switching and 360 px list/form layouts with no page errors. This does not establish performance or usability targets with representative users.

Evidence: [desktop EN](screenshots/us1-desktop.en.png), [mobile PT](screenshots/us1-mobile.pt.png), [form PT](screenshots/us1-form.pt.png). The images contain synthetic test fixtures. The [activity diagram](../../artefacts/sprint1/activity-catalogue.en.mmd) records authorisation, validation and persistence; US1 does not generate event notifications.

Backend tests: `cd app/backend`, install `requirements-dev.txt`, run `python -m pytest -q`. Tests use an isolated Mongo-compatible in-memory database; a live MongoDB/Atlas integration test has not been run. Parent/component checks span multiple documents and are not transactional; simultaneous structural changes across products need a transaction or equivalent coordination before production use.

Browser check: start Vite (`npm run dev` in `app/frontend`), install Chromium (`python -m playwright install chromium`), then run `python tests/browser_catalogue.py` from `app/backend`. It starts a temporary backend with real catalogue routes, a test identity and an in-memory database on port 8000, refuses to replace an existing server, and uses synthetic image fixtures. Screenshots are saved in `docs/sprint1/screenshots/`; they demonstrate the UI, not production data. Historical snapshot behavior cannot be validated until US3 exists.

## Sources and scope

- [Assignment](../assignment/engreq_tp2_2026_27_sprint1.pdf), section 1.3, US1 and US3: catalogue fields, simple/composite products and selection of catalogue products when creating offers.
- [SRS](../srs/latex/amaply-srs.tex), sections 3, 4, 7 and 8: functional requirements, data rules, quality and localisation.
- [Planning decisions](scrum/03_12/planning-meeting-agenda.en.pdf), sections 4.6 and 6.5: repository image storage; composite pricing remains unanswered.

The SRS describes offers rather than a separate catalogue resource. Separating reusable product definitions (US1) from period-specific commercial terms (US3) is a design proposal supporting the assignment. Catalogue composition is distinct from the SRS offer types: seasonal basket and individual product (FR-20).

## Acceptance criteria

| ID | Observable acceptance criterion | Traceability / status |
|---|---|---|
| AC1 | An authenticated producer can create and list their catalogue products, with stable identifiers after saving. | Assignment US1; supports FR-19. Separate catalogue resource is proposed. |
| AC2 | Each saved/retrieved product includes name, brief description, photograph, reference price and delivery unit. | Assignment US1 explicitly; FR-19 partially covers these fields on offers. |
| AC3 | A product can be simple or composite. A composite can reference catalogue products that remain independently selectable for offers. | Assignment US1; composite representation is proposed. FR-20 supports baskets and individual products. |
| AC4 | Catalogue composition does not freeze a seasonal basket's contents for every delivery. | FR-20, FR-22. Delivery-specific composition belongs outside the catalogue definition. |
| AC5 | A producer cannot read or modify another producer's private catalogue, even through direct API calls. Requests enforce authorised AMAP context. | Derived catalogue rule supporting NFR-S-04 and NFR-O-03. |
| AC6 | A reference price identifies its currency and applies per delivery unit. Language changes do not change stored price or unit; display uses the selected locale. | FR-19, LOC-03, LOC-05, LOC-06; per-unit interpretation is proposed. |
| AC7 | Invalid input receives clear validation errors. Component references exist, have the same producer and AMAP, and cannot create cycles. | Proposed integrity rules supporting FR-19 and DR-04. |
| AC8 | A producer can edit product definitions without silently changing existing offer or subscription terms. | Proposed behavior protecting FR-24 and DR-02 commitments. |
| AC9 | Catalogue creation/viewing works at 360 px width, with English/Portuguese UI and preserved accented product text. | NFR-U-03, LOC-01, LOC-02. |
| AC10 | US3 can retrieve catalogue products by stable ID; offer creation rechecks product ownership and AMAP authorisation on the server. | Assignment US3; FR-19, DR-01, NFR-S-04. |

FR-21 concerns planned production quantities, not catalogue CRUD. The backlog's existing FR-19/FR-20/FR-21 mapping is partial; this table provides the more precise interpretation without changing the SRS.

## Proposed product response

```json
{
  "id": "product-basket-01",
  "amap_id": "amap-porto",
  "producer_id": "producer-01",
  "kind": "composite",
  "name": "Seasonal vegetable basket",
  "description": "A selection of seasonal vegetables.",
  "image_path": "/images/products/vegetable-basket.webp",
  "delivery_unit": "basket",
  "reference_price": { "amount": "15.00", "currency": "EUR" },
  "components": [
    { "product_id": "product-carrot-01", "quantity": "1.5", "unit": "kg" }
  ],
  "version": 1,
  "created_at": "2026-12-07T12:00:00Z",
  "updated_at": "2026-12-07T12:00:00Z"
}
```

The IDs are illustrative; the referenced carrot would need to exist. Amounts and quantities use decimal strings in JSON and decimal arithmetic internally to avoid binary floating-point rounding. No storage format is mandated here.

| Field | Proposed meaning / validation |
|---|---|
| `id`, `producer_id`, `amap_id` | Server-controlled identity and ownership. Derive producer and authorised AMAP context from authentication; never trust ownership supplied in a request body. AMAP context selection must follow the other developer's membership contract. |
| `kind` | `simple` or `composite`; independent of US3's seasonal-basket/individual-product offer type. |
| `name`, `description` | Required nonblank Unicode text. Maximum lengths remain to be chosen/documented during implementation. |
| `image_path` | Required repository-managed image reference. `/images/products/` is a proposed URL, not an existing serving route. File placement, selection/upload mechanism and serving still need defining. |
| `delivery_unit` | Stable unit code (for example `kg`, `unit`, `basket`) displayed with a translated label. Initial allowed units require agreement. |
| `reference_price` | Nonnegative decimal amount per one delivery unit, with explicit currency. Currency precision/rounding rules require agreement; EUR launch support follows LOC-10's provisional assumption. |
| `components` | Empty for simple products. For composites, references to same-producer/same-AMAP products; positive decimal quantity with the referenced product's unit when specified. Optional quantities may represent variable composition; final requiredness remains open. No automatic unit conversion or price summation. |
| `version` | Server-controlled integer incremented on edits, supporting offer snapshots and detection of stale selections. |
| `created_at`, `updated_at` | Server-generated UTC timestamps. |

## Proposed API boundary

All paths use the existing `/api` prefix. These are future contracts; current catalogue endpoints are stubs.

| Method and path | Purpose / response |
|---|---|
| `GET /api/catalogue` | List the authenticated producer's products in the authorised AMAP context; `200 {"items": [Product]}`. |
| `POST /api/catalogue` | Create from editable fields; `201 Product`. |
| `GET /api/catalogue/{id}` | Retrieve an authorised product; `200 Product`. |
| `PATCH /api/catalogue/{id}` | Update editable fields; `200 Product` with incremented version. |

Editable fields: `kind`, `name`, `description`, `image_path`, `delivery_unit`, `reference_price`, `components`. Revalidate the whole resulting product after a patch. Proposed errors: `401` unauthenticated, `403` producer permission missing, `404` product absent or outside authorised ownership/scope, `422` invalid fields/references. Pagination, concurrent-edit behavior and error-body details must be fixed before implementation. Deletion is outside this initial contract until historical references are addressed.

## What Joana should implement in US3

1. Load the producer's catalogue for the authorised AMAP and select by `product_id`, never by name.
2. Submit selected product IDs and versions along with offer-specific terms. Re-read products on the backend, check producer/AMAP ownership and compare versions. Proposed stale-selection behavior: return `409` and ask the producer to refresh rather than silently accepting changed definitions.
3. Store a server-generated snapshot for each offer item: product ID/version, name, description, image reference, kind, component definitions and delivery unit. Preserve the effective component definitions too, so edits to a referenced component do not rewrite an existing offer. A version number alone is not historical storage.
4. Prefill the offer price from the reference price, then record the explicitly agreed offer price/currency separately. Do not automatically sum component prices. Changing a catalogue price must not recalculate existing offers/subscriptions.
5. Own the subscription period, selected delivery dates, availability per date, offer type, payment methods and instalments. Validate dates against US2 and availability under FR-19. These do not belong on catalogue products.
6. Preserve seasonal-basket flexibility under FR-20/FR-22; a composite reference list is not a guaranteed fixed basket for every delivery.

Snapshot rationale: preserve agreed terms (FR-24, DR-02) while allowing catalogue maintenance. This is a proposed design, not an explicit SRS storage requirement. Replacing an image at the same path can change an old offer's appearance; immutable/versioned image paths are proposed for preservation.

## Decisions still to confirm

| Question | Impact |
|---|---|
| Fixed composite price or sum of parts? Can components be sold in the same offer? | Planning question 6.5 remains open. US1 supports independent product references; it does not decide offer restrictions or price calculation. |
| Must composites list components/quantities? Are nested composites allowed? | Final schema and validation; reject cycles regardless of nesting policy. |
| Allowed units, price precision, currency and zero-price policy? | Inputs and monetary validation. Nonnegative amounts above are a proposal. |
| Image location, serving and selection/upload mechanism? | `image_path` must resolve to an available repository asset. |
| How is an active, authorised AMAP supplied by the revised account model? | Integrate with the other developer's contract without fixing single-role/single-AMAP assumptions here. |
| Response shapes, version conflict handling and snapshot fields accepted by US3? | Confirm with Joana before treating this API contract as final. No agreement or contact with her is recorded here. |

## Handoff verification

When implemented, verify: create/list/retrieve a simple product and a composite; select a component independently in US3; reject foreign producer/AMAP references and cycles; retain decimal/unit values across language changes; create an offer, edit its source products and confirm historical offer terms remain unchanged; reject stale selections; check both languages at 360 px. These are planned checks, not completed test results.

## Live Atlas follow-up (12 December 2026)

US1 and US6 passed the real Atlas verification, including agreed-price preservation, delivery recording and repeat safety, without Atlas-specific code fixes. This supersedes earlier statements that no live verification had been run. See the [US7 verification record](us7-kpi-contract.en.md) for scope, reproducible commands, cleanup and remaining limits. Credentials remain local and ignored.

## Seasonal basket quantities (18 December 2026)

Source: producer feedback supplied by Bendik in this session. Catalogue basket components remain editable: change exact amounts, add/remove products, or select an approximate range. Each component now accepts nullable decimal-string `quantity_min` and `quantity_max` alongside existing `quantity`. Use either a positive exact quantity, both positive range bounds with minimum ≤ maximum, or all null for unspecified composition. Exact and range quantities cannot coexist. The same three-decimal precision and unit validation apply. Existing products require no migration. Ranges are estimates, not guaranteed fulfilment amounts, and are not added into the reference price. Catalogue edits increment the product version; existing offer/subscription snapshots stay unchanged. US3 already copies component dictionaries into offer snapshots, including these range fields. Per-delivery composition changes for already published offers remain separate from this catalogue change. API tests and the catalogue browser check cover range creation/editing/reload and invalid ranges.
