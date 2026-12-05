# Assignment-to-SPEC compliance review

**Status:** Source-checked draft; implementation evidence remains separate.
**Review date:** 2026-12-05.
**Review authority:** Project owner authorized self-review without a second
member. This is not a lecturer's approval.
**Sources:** supplied `RUBRIK.md`, supplied `TOPIK-3.md` (Varian B), `SPEC.md`,
project `README.md`, and ticket files.

A mapping means a requirement is represented in the specification; it does not
mean it is implemented or demonstrated.

## Rubric criteria

| Supplied rubric criterion | SPEC / project mapping | Review result |
|---|---|---|
| Progress: W1 (7 points), W3 (8), W5 (10); each referenced milestone has listed pass/fail items and late-pass half credit | Rubric refers to milestone items in `README.md`; the supplied project README has no W1/W3/W5 item lists. | **Unverifiable external input.** Do not invent the item lists or claim milestone points. The SPEC milestone plan is not a substitute for the missing rubric checklist. |
| Core stack: 25 points; `docker compose up` from README, core services active, minimum scale, dirty data handled | SPEC §§3, 6–7, 16–17.5; T007, T024. | **Specified, implementation evidence pending.** Rubric says `docker compose up`; SPEC's command is `docker compose up --build`. Both forms must be verified, and the final README command must start the required system. |
| Signature challenge: 10 points; topic acceptance criteria are met and demoable | Supplied Topic 3B acceptance criteria; SPEC §§10–12, 14–17; T010, T014–018, T020–025. | **Mapped.** A synthetic day/night profile and balanced 10/30/60 cm assignment are now documented as assumptions. Actual simulator, water response, traceability, cooldown, and demo evidence remain to be tested. |
| Reproducibility: 5 points; lecturer's computer runs without manual repair | SPEC §§2.3, 16–17.5; T007, T024. | **Specified, not demonstrated.** Requires clean-checkout Compose and workflow acceptance. |
| Report: 10 points; minimum content, data-supported findings, AI statement | SPEC §17.7; T025. | **Specified, not delivered.** Findings must come from verified data; the AI statement belongs in the final report. |
| Presentation/demo: 10 points; simulator-to-dashboard flow, time appropriate, video available | SPEC §17.7; T025. | **Partially specified.** Flow and video are listed. The supplied rubric provides no numeric duration, so none is invented; the team must use the course presentation constraint if separately provided. |
| Individual contribution: 15 points per member; at least one visible Git component, reflection, Q&A including explaining and making a small change | SPEC §§17.6–17.7; T006, T025. | **Mapped, evidence pending.** Commit, reflection, explanation, and modification evidence are required. Student identifiers and member confirmations were not supplied and remain unknown. |
| Optional bonus up to 5 points; examples include ML, schema registry, automated tests, notifications, or lecturer-approved feature | Rubric Bonus section. | **Optional, not a required acceptance target.** No bonus feature or lecturer approval is inferred. |

## Topic 3B — Open-field irrigation

| Supplied Topic 3B criterion | SPEC / ticket mapping | Review result |
|---|---|---|
| At least 12 soil sensors, 2 weather stations, 6 valves and the listed measurements/ranges | SPEC §§4.1, 5.3, 17.1; T001, T009–010. | **Specified.** Device counts, fields, units, and normal ranges are represented. Sensor depth pairing is an explicitly labeled implementation assumption: each zone has two sensors at different depths and the overall distribution is four each at 10/30/60 cm. |
| Daily realistic weather cycle and gradual soil drying followed by recovery after rain/irrigation | SPEC §6.2; T010. | **Specified as a synthetic assumption; implementation/evidence pending.** The simulator must be deterministic and cannot autonomously open a valve; recovery through irrigation requires an authorized simulated actuation event. |
| Signature water-balance recommendation per block; defer when rain is detected | SPEC §§11–12; T016–018. | **Specified, implementation/evidence pending.** Recommendation is advisory and separate from valve actuation. |
| Acceptance 1: at least 20 devices and realistic diurnal/soil response pattern | SPEC §§4, 6, 17.1; T010. | **Mapped.** Count is fixed; measured time-series tests and a run report remain required. |
| Acceptance 2: signature recommendation follows rules, is traceable to trigger data, and has cooldown/non-repeat behavior | SPEC §§11–12, 14; T016–018, T020–024. | **Mapped, implementation/evidence pending.** Trigger, source data, lifecycle, and re-arm/cooldown behavior must be queryable and tested. |
| Acceptance 3: warehouse answers abnormal-zone frequency and recommendations/irrigation per zone per day | SPEC §14.2; T020–022. | **Mapped, implementation/evidence pending.** Required grains/queries and actual results are not yet evidence. |
| Acceptance 4: DQ report explains time format and impossible-value handling with counts | SPEC §§5, 7, 17.2, 17.7; T011, T019, T021, T024–025. | **Mapped, implementation/evidence pending.** Report must distinguish configured, injected, detected, and handled counts. |
| Sample message and required envelope fields | Topic 3B message example; SPEC §5; T001. | **Mapped.** Canonical envelope is documented in `docs/message-schema.md`; it is a project implementation decision, not a claim that the lecturer mandates the example's exact shape. |
| Dirty-data examples: physical outliers, nulls, mixed time formats/time zones, duplicate messages | Topic 3B data-quality list; SPEC §7; T011, T013. | **Mapped.** The implementation must account for each chosen injection and retain raw provenance. |
| 5/30-minute KPIs, out-of-range alerts, abnormal duration or irrigation totals | Topic 3B KPI section; SPEC §§9, 12, 14–15; T014, T017–023. | **Mapped, implementation/evidence pending.** Coverage and query results still require verification. |
| Suggested warehouse facts/dimensions | Topic 3B star-schema suggestion; SPEC §14; T020–022. | **Mapped.** Suggestions are represented as project requirements without claiming the lecturer requires a specific physical schema beyond the supplied criteria. |

## Discrepancies and evidence boundaries

1. The W1/W3/W5 checklist named by the rubric is absent from the supplied
   project README and files. Request the source when it becomes available;
   until then, progress milestone scoring cannot be verified.
2. The supplied Topic 3B requires sensor depths but does not prescribe which
   zone receives which depth. SPEC §4.1 records a balanced mapping as a
   configurable simulation assumption, not an official requirement.
3. The rubric provides no numeric presentation duration. No duration is
   inferred from the phrase “time appropriate”.
4. No student IDs, individual availability, or member confirmations are
   present in the supplied materials. They remain unknown; owner assignments
   are unchanged.
5. Self-review was authorized by the project owner. It must not be described
   as independent peer review or lecturer approval.

The matrix was checked row-by-row against the supplied source files. No
unavailable rubric item, student detail, or approval is represented as known.
