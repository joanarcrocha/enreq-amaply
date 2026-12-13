# Architecture and models (Sprint 1)

[Português](architecture.pt.md)

Required by the assignment: report item 2 (component diagram and domain model) and item 3 (activity diagrams, or similar, of the modelled processes, including authorisations and notifications). Diagram sources go in `artefacts/sprint1/`; the existing SRS diagrams are in [docs/srs/diagrams](../srs/diagrams) and can be reused as a starting point, for example the seasonal-basket domain and subscription states, but must be adapted to the Sprint 1 scope.

## Checklist

| Artefact | Source file | Status | Notes |
|---|---|---|---|
| Component diagram | `artefacts/sprint1/components.*` | To do | Depends on [tech-stack](tech-stack.en.md) |
| Domain model | `artefacts/sprint1/domain.*` | To do | Reuse and reduce the SRS domain model |
| Activity: define catalogue (S1-US1) | `artefacts/sprint1/activity-catalogue.*` | To do | Include role authorisation |
| Activity: define period and notify producers (S1-US2) | `artefacts/sprint1/activity-period.*` | To do | Include notification |
| Activity: create offer (S1-US3) | `artefacts/sprint1/activity-offer.*` | To do | |
| Activity: subscribe (S1-US4) | `artefacts/sprint1/activity-subscription.*` | To do | Payment choice and instalments |
| Activity: calculate amounts (S1-US5) | `artefacts/sprint1/activity-settlement.*` | To do | Carried-over balances |
| Activity: record delivery (S1-US6) | `artefacts/sprint1/activity-delivery.en.mmd` | Draft implemented | Quantity adjustments, permissions and notification retries; [contract](us6-delivery-contract.en.md) |
| Activity: KPIs (S1-US7) | `artefacts/sprint1/activity-kpis.en.mmd` | Implemented | Authorisation, grouping, averages and coverage |
| REST API outline (resources, verbs) | `artefacts/sprint1/api.*` | To do | Assignment requires REST design |

## Authorisation matrix (to fill)

| Action | Producer | Co-producer | AMAP manager |
|---|---|---|---|
| TBD | | | |
