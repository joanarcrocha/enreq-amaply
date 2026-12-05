# Sprint planning (Sprint 1)

[Português](sprint-planning.pt.md)

**Update after the meeting of 3 December 2026: Joana and Bendik switch the stories proposed for each, and US7 is back in scope as a committed story (the "Stretch" row below is superseded); see [planning-meeting-agenda](planning-meeting-agenda.en.md). The distribution below was recalculated on 5 December 2026 to apply that switch: Joana owns the foundations, the Enabler and S1-US3; Bendik owns S1-US1, S1-US6 and S1-US7; Rodrigo keeps S1-US2, S1-US4 and S1-US5. Status of this proposal: prepared on 3 December 2026, recalculated on 5 December 2026, not yet agreed by the team. It is not a record of a held meeting; the meeting itself is recorded in [scrum-log](../scrum-log.en.md) once it happens.** Hour figures are estimates by the author of this proposal, to be revised by the team. Individual availability has not been collected and must be confirmed before the distribution is final.

## Context and capacity

The assignment foresees groups of 4 or 5 students ([assignment](../../../assignment/engreq_tp2_2026_27_sprint1.pdf), section 1.1). The group has 3, so the same scope falls on fewer people: with 5 members each would carry about 20% of the work, with 3 each carries about 33%, which is 67% more per person. The proposal therefore (1) protects the critical path, (2) separates what is committed from what is a stretch goal, and (3) keeps the load equal between members. It is advisable to tell the lecturer that the group has 3 members and to ask whether the expected scope is adjusted; this is not assumed here.

Sprint: 23 November to 13 December 2026. Planning date: to be recorded.

## Sprint goal (proposal)

Deliver a working end-to-end flow (catalogue, period, offer, subscription, delivery, amount calculation) on a pilot AMAP Porto dataset, with the report and evidence of the Scrum process.

## Commitment

| Level | Stories | Rationale |
|---|---|---|
| Committed | Enabler, S1-US1, S1-US2, S1-US3, S1-US4, S1-US6, S1-US5, S1-US7 | MVP and MVI1 of the [story mapping](../../story-mapping.en.md): they form the core flow. |
| Stretch (superseded) | S1-US7 | Originally a stretch goal (MVI2; it only reads data produced by the other stories). Joana put it back in the commitment after the meeting, so it is now committed and is the first story to simplify if time runs out. |
| Minimum for S1-US5 | Calculation with carried-over balance, no exceptions | It is the most complex rule; the exact rules depend on the client (see [backlog](../../backlog.en.md), open points). |

## Distribution (proposal)

Principle: each member owns whole stories (design, code, tests and report section), which keeps responsibility clear and matches the assignment (one owner per story). Shared meetings (planning 2 h, stack decision 3 h, story-mapping confirmation 1 h) are not counted below: 6 h for each member. The Scrum Master carries the ceremony overhead, so she receives slightly fewer technical hours.

| Member | Owned items | Hours |
|---|---|---|
| Joana Rocha (Scrum Master) | Foundations and design: domain model 3 h, API outline 3 h, component diagram 2 h, authorisation matrix 1 h; app skeleton 4 h; Enabler (authentication, roles, multi-AMAP) 8 h; S1-US3 (10 + 1 + 1.5); report section 2 (2 h); final report review (3 h); Scrum duties: client meeting preparation 2 h, daily-scrum notes 2 h, delivery-format check 0.25 h, review 1 h, retrospective 1 h, backlog update 1 h, final push 0.5 h | 46.25 h |
| Bendik Halstensen | S1-US1 (code 10 h, activity diagram 1 h, report 1.5 h); S1-US6 (8 + 1 + 1.5); S1-US7 (6 + 1 + 1.5); demo data (3 h); non-functional requirements 4 h; report sections 1, 3, 4 and 6 (1 + 2 + 1 + 2) | 44.5 h |
| Rodrigo Monteiro | S1-US2 (8 + 1 + 1.5); S1-US4 (10 + 1 + 1.5); S1-US5 (12 + 1 + 1.5); business-rule and API tests 6 h; demo rehearsal 1 h | 44.5 h |

Total owned: 135.25 h (45.1 h on average) plus 6 h of shared meetings per member, about 51 h each. Differences between members are under 2 h. A plain swap of the proposed stories would have given Joana 55.25 h and Bendik 35.5 h; to keep the load equal, the non-functional requirements and report sections 3, 4 and 6 (9 h) were moved to Bendik, while section 2 stays with Joana because it describes the foundations she builds. This rebalancing is an assumption of this proposal, to be confirmed by the team. S1-US5, the riskiest story, goes to the member with the least ceremony load and also owns its tests.

## Dependencies and order

1. Joana: skeleton and Enabler first, since every story needs a signed-in user with a role.
2. In parallel, while the Enabler is being built, Bendik and Rodrigo do the design of their stories and develop against a temporary stub of the authentication.
3. S1-US3 (Joana) needs S1-US1 (Bendik) and S1-US2 (Rodrigo); S1-US4 (Rodrigo) needs S1-US3; S1-US6 (Bendik) needs the subscription model of S1-US4; S1-US5 (Rodrigo) needs S1-US4 and S1-US6; S1-US7 (Bendik) needs S1-US5 and S1-US6.

| Window | Focus |
|---|---|
| 3 to 5 Dec | Planning, stack decision, story-mapping confirmation, client meeting booked; domain model and designs |
| 5 to 8 Dec | Skeleton and Enabler; S1-US1 and S1-US2 |
| 8 to 10 Dec | S1-US3, S1-US4, start of S1-US6 |
| 10 to 12 Dec | S1-US5, S1-US6, S1-US7; tests; report sections |
| 12 to 13 Dec | Report review, screenshots, demo, sprint review, retrospective |

## Risks

| Risk | Mitigation |
|---|---|
| Only 3 members for a scope sized for 4 or 5 | S1-US7 is the first story to simplify; S1-US5 with a minimum rule; inform the lecturer |
| Client answers arrive late (payments, balances, KPI formulas) | Book the meeting in the first days and implement with documented assumptions |
| Chain of dependencies blocks the others | Early skeleton and Enabler; stubs for authentication |
| Unequal availability (student-workers) | Collect each member's hours per day before closing the distribution |

## To confirm in the meeting

- Availability of each member until 13 December.
- Agreement with the distribution, the commitment level and the Enabler story.
- Stack (see [tech-stack](../../tech-stack.en.md)).
