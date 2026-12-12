# Product backlog (Sprint 1)

[Português](backlog.pt.md)

Source of the stories: [assignment](../assignment/engreq_tp2_2026_27_sprint1.pdf), section 1.3. The traceability column links each story to the SRS requirements and backlog items ([SRS](../srs/latex/amaply-srs.tex), Sections 3 and 11). **Mapping and estimates are drafts to be confirmed by the team; nothing here has been validated with the client yet.**

Roles: **Producer**, **Co-producer**, **AMAP manager** (called "Gestor" in the assignment and "coordinator" in the SRS; to be confirmed as the same role).

| ID | Story (short) | Role | Depends on | SRS trace (draft) | Owner | Estimate | Status |
|---|---|---|---|---|---|---|---|
| S1-US1 | Define product catalogue (simple and composite products: name, description, photo, reference price, delivery units) | Producer | Accounts/roles | FR-19, FR-20, FR-21 (US-12, US-13) | Bendik | 12.5 h | Implemented; review pending |
| S1-US2 | Define subscription period (start/end, delivery dates) and notify producers automatically | AMAP manager | Accounts/roles | FR-17, FR-18 (US-11), FR-30 (US-19) | Rodrigo | 10.5 h | To do |
| S1-US3 | Create offer in the period (dates, products from catalogue, payment methods and instalments) | Producer | S1-US1, S1-US2 | FR-19, FR-20, FR-42 (US-12, US-24) | Joana | 12.5 h | Implemented; review pending (contract in [us3-offer-contract](us3-offer-contract.en.md)) |
| S1-US4 | Subscribe to the offer (products, quantities per date, payment method and instalments) | Co-producer | S1-US3 | FR-24, FR-25 (US-14, US-15) | Rodrigo | 12.5 h | To do |
| S1-US5 | Calculate amounts payable by co-producers and receivable by producers, carrying over balances from previous periods | AMAP manager | S1-US4, S1-US6 | FR-38, FR-39, FR-41, FR-45 (US-23, US-24, US-26) | Rodrigo | 14.5 h | To do |
| S1-US6 | Record delivery, adjusting quantities against the subscription (positive and negative) | Producer | S1-US4 | FR-28, FR-35, FR-36 (US-18, US-22) | Bendik | 10.5 h | Implemented against allocation contract; US4 integration pending |
| S1-US7 | View KPIs: value delivered per producer, per delivery and per period; average value subscribed per co-producer per delivery and per period | AMAP manager | S1-US5, S1-US6 | Assignment US7; FR-19/24/28/38, DR-02–04 (see KPI contract) | Bendik | 8.5 h | Implemented; formulas await client validation |
| Enabler | Authentication and roles (Producer, Co-producer, AMAP manager), multi-AMAP data model | All | None | FR-01, FR-02 (US-01) | Joana | 8 h | To do |

US1 and US3 integration: see the [catalogue acceptance criteria and product/API contract](us1-us3-contract.en.md). US1 is implemented; US3 integration and client validation remain pending.

US6: see the [delivery contract](us6-delivery-contract.en.md) for SRS acceptance criteria, required US4 allocations, immutable recording, pending resolutions and US5/US7 integration. Business financial rules remain unconfirmed.

Notes:
- The Enabler is not a story in the assignment. It is listed because every story needs a signed-in user with a role; including it is a team decision to be recorded in [scrum-log](scrum/scrum-log.en.md).
- Dependencies come from the data each story needs (a subscription needs an offer, an offer needs a catalogue and a period, a delivery needs a subscription). S1-US5 also depends on S1-US6 because balances use delivered quantities (to be confirmed with the client).
- Open points to validate with the client: whether notifications in S1-US2 are e-mail, in-app or both; payment methods and instalment rules; how "balance carried over" is defined; the exact KPI formulas.

US7 formulas and verification: [KPI contract](us7-kpi-contract.en.md). FR-55 concerns sustainability and is not the direct source of these management KPIs.
