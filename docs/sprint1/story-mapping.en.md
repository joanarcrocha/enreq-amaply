# Story mapping (Sprint 1)

[Português](story-mapping.pt.md)

The assignment requires, for each story, a priority in **MVP / MVI1 / MVI2 / Backlog** and a detailed written justification (except for Backlog). **Status: draft proposal, to be decided by the team and revalidated with the client.** The justifications below are derived from the dependencies in the [backlog](backlog.en.md), not from client input.

## Backbone (user activities in time order)

Set up users and roles → Define catalogue → Define period → Create offer → Subscribe → Deliver → Settle accounts → Monitor KPIs

## Proposed map

| Release | Stories | Justification (draft) |
|---|---|---|
| MVP | Enabler, S1-US1, S1-US2, S1-US3, S1-US4 | Smallest end-to-end flow that delivers value: without a catalogue, a period, an offer and a subscription there is nothing to deliver or settle. Each depends on the previous one, so none can be postponed without breaking the chain. |
| MVI1 | S1-US6, S1-US5 | Delivery (US6) closes the physical cycle and provides the actual quantities that settlement (US5) needs. Both need subscriptions to exist, so they follow the MVP. US5 is the most complex (balances carried over) and stays after delivery because it uses delivered quantities. |
| MVI2 | S1-US7 | KPIs only read data produced by deliveries and subscriptions; they add management insight but no step of the core flow depends on them. |
| Backlog | Remaining SRS stories | Out of Sprint 1 scope. |

## Per-story justification (to complete)

For each story the final report needs: owner, release, written justification and screenshots. Track them here:

| Story | Owner | Release | Final justification | Screenshots |
|---|---|---|---|---|
| S1-US1 | Bendik | MVP (draft) | To write | Pending |
| S1-US2 | Rodrigo | MVP (draft) | To write | Pending |
| S1-US3 | Joana | MVP (draft) | To write | Pending |
| S1-US4 | Rodrigo | MVP (draft) | To write | Pending |
| S1-US5 | Rodrigo | MVI1 (draft) | To write | Pending |
| S1-US6 | Bendik | MVI1 (draft) | To write | Pending |
| S1-US7 | Bendik | MVI2 (draft) | To write | Pending |
