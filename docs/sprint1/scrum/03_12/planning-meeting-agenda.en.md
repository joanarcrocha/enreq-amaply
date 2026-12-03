# Planning meeting: decisions to take (Sprint 1)

[Português](planning-meeting-agenda.pt.md)

Working document for the team meeting. The "Decision" column is filled in during the meeting and the outcome is then copied to [scrum-log](../scrum-log.en.md). Related proposals: [sprint-planning](sprint-planning.en.md), [backlog](../../backlog.en.md), [story-mapping](../../story-mapping.en.md), [tech-stack](../../tech-stack.en.md). Deadline: 13 December 2026.

Meeting date: 3 December 2026  Attendees: 3 (the whole group)  Duration: 35 min

## 1. Team and capacity (10 min)

| # | Decision | Proposal | Decision |
|---|---|---|---|
| 1.1 | Availability of each member per day until 13 December | Each member states hours per day; the distribution is adjusted to it | Everyone can work evenly (equal availability); hours per day not recorded |
| 1.2 | Scrum Master | Joana Rocha | Scrum Master: Joana Rocha. Product Owner: Bendik Halstensen |
| 1.3 | Inform the lecturer that the group has 3 members (the assignment expects 4 or 5) and ask whether the scope is adjusted | Yes, in the next class | Done: the group already talked to the lecturer (outcome on the scope not recorded) |

## 2. Scope (15 min)

| # | Decision | Proposal | Decision |
|---|---|---|---|
| 2.1 | Keep the Enabler story (authentication, roles, multi-AMAP) in the backlog | Yes: every story needs a signed-in user with a role | Yes, the Enabler story stays |
| 2.2 | Story mapping | MVP: Enabler, US1 to US4. MVI1: US6, US5. MVI2: US7. Rationale in [story-mapping](../../story-mapping.en.md) | Not relevant (no decision needed) |
| 2.3 | Commitment level | Committed: all except US7. US7 is a stretch goal | US7 was ignored in the meeting and added back afterwards by Joana (3 December 2026): all 7 stories are in scope; split per member to be fixed |
| 2.4 | Minimum version of US5 if time runs short | Calculation with carried-over balance, no exceptions | Not relevant (no decision needed) |
| 2.5 | Confirm the SRS role "coordinator" is the assignment's "AMAP manager" | Yes, to be validated with the client | Confirmed: coordinator is the AMAP manager |

## 3. Work distribution (15 min)

| # | Decision | Proposal | Decision |
|---|---|---|---|
| 3.1 | Owner per story | Joana: US1, US6, US7. Bendik: foundations, Enabler, US3. Rodrigo: US2, US4, US5 | Joana and Bendik switch the stories proposed for each; to be fixed (see open points) |
| 3.2 | Hours per story | Estimates in [sprint-planning](sprint-planning.en.md), to be reviewed by each owner | Not relevant (no decision needed) |
| 3.3 | Cross-review of each story | Each story is reviewed by a member other than its owner | Not relevant (no decision needed) |
| 3.4 | Who writes which report section | Joana: 1 and final review. Bendik: 2, 3, 4, 6. Each owner: own section 5 | Each member writes the sections of their own stories; Joana does the final review |

## 4. Technology stack (30 min)

Constraints from the assignment: freely accessible technologies, REST design, justified choices. The stack should be the one the team already knows best, because there are about 10 days. Experience of each member with each option must be stated before choosing.

| # | Area | Options to compare | Criteria | Decision |
|---|---|---|---|---|
| 4.1 | Backend REST | Python (FastAPI or Django REST), Node.js (Express or NestJS), Java (Spring Boot), .NET | Team experience, REST support, speed of development | Python (framework not recorded) |
| 4.2 | Database | PostgreSQL, MySQL, SQLite (only for demo) | Relational model, free licence, ease of setup | MongoDB |
| 4.3 | Frontend | Responsive web (React, Vue or server-rendered pages) | 360 px smartphone support, simplicity for low digital literacy | React |
| 4.4 | Authentication and roles | Library of the chosen framework, JWT or session | Role-based access, password hashing | Not relevant (no decision needed) |
| 4.5 | Notifications (US2) | E-mail (SMTP test server), in-app, or both | Depends on the client answer in 6.1 | In-app notifications (demo version) |
| 4.6 | Image storage (US1) | Local files, database, free object storage | Simplicity | Product images are stored in the GitHub repository (clarified by Joana after the meeting) |
| 4.7 | API documentation | OpenAPI/Swagger | Contract visible to the client | Either OpenAPI or Swagger is accepted |
| 4.8 | Tests | Unit tests for the balance calculation and API tests | Time available | Not relevant (no decision needed) |
| 4.9 | Language of the interface | Portuguese (pilot in Porto), English optional | SRS localisation requirements | Main language English, with a translator added for Portuguese |

## 5. Working method (15 min)

| # | Decision | Proposal | Decision |
|---|---|---|---|
| 5.1 | Task board | One board with the tasks of the proposal (GitHub Projects or similar) | Not relevant (no decision needed) |
| 5.2 | Git workflow | One branch per story and merge into `main` after cross-review | Agreed with the proposal |
| 5.3 | Who commits | Each member commits their own work with their own identity | Agreed |
| 5.4 | Definition of Done | Code works in the demo, API follows REST, story has screenshots and its report section, reviewed by another member | Not relevant (no decision needed) |
| 5.5 | Daily scrum | At the start of every practical class plus a short online check-in on other days; notes by the Scrum Master | Dates: 3, 5, 9 and 12 December; hours to be decided |
| 5.6 | Internal freeze of code and report | Code freeze on 11 December, report review on 12 December | Code freeze on 12 December at 23:59 (clarified by Joana after the meeting). The report is written section by section during the sprint; on 13 December only the report is worked on |
| 5.7 | Sprint review date and format | To agree with the lecturer; demo of the full flow | Not relevant (no decision needed) |
| 5.8 | Submission format and channel of the report | To confirm with the lecturer | Not relevant (no decision needed) |

## 6. Client meeting (15 min)

Decide the date (proposal: within the next 3 days, because US3, US4, US5 and US7 depend on the answers) and who attends. Questions to ask, each linked to the story it affects:

| # | Question | Story |
|---|---|---|
| 6.1 | Notifications to producers when a period starts: e-mail, in-app or both? | US2 |
| 6.2 | Which payment methods exist and how can payments be split (instalments, percentages, dates)? | US3, US4 |
| 6.3 | Who pays whom: does the co-producer pay the AMAP or the producer directly? | US5 |
| 6.4 | What is the "balance carried over from previous periods" and how is it settled (credit, debt, refund)? | US5 |
| 6.5 | How is a composite product priced: fixed price or sum of its parts? Can the parts be sold separately in the same offer? | US1, US3 |
| 6.6 | Can the delivered quantity exceed the subscribed one, and how is the difference charged? | US6 |
| 6.7 | Exact formula of each KPI (value delivered per producer, per delivery, per period; average subscribed value per co-producer) | US7 |
| 6.8 | Can several subscription periods overlap in the same AMAP? | US2 |
| 6.9 | Which SRS comments from the stakeholders apply to the non-functional requirements of this sprint? | All |

## 7. Closing (5 min)

- Record decisions and open points in [scrum-log](../scrum-log.en.md) (planning section) and update the owners in [backlog](../../backlog.en.md).
- Fill in the stack in [tech-stack](../../tech-stack.en.md).
- Next daily scrum: 5 December 2026

## Client meeting (section 6) outcome

The client meeting is to take place during the sprint; the date is not set. The questions in section 6 are still unanswered.

## Open points after the meeting

- Distribution: US7 is back in scope, so there are 7 stories for 3 members (2, 2 and 3). The meeting decided that Joana and Bendik switch their proposed stories (Joana: foundations, Enabler, US3; Bendik: US1, US6, US7; Rodrigo: US2, US4, US5), which gives 1, 3 and 3 stories, so the final split has to be fixed. Options are in the reply to this update and in [sprint-planning](sprint-planning.en.md).
- Hours of the daily scrums on 3, 5, 9 and 12 December.
- Framework in Python.
- Outcome of the conversation with the lecturer about the group size.

Source: notes taken by Joana Rocha during the meeting. Items marked "Not relevant" had no decision.
