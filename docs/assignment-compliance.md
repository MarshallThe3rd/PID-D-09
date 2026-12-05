# Assignment-to-SPEC compliance review

**Status:** Review draft; discrepancies are not approved SPEC changes.
**Sources reviewed:** project-provided `RUBRIK.md` and `TOPIK-3.md`, current
`SPEC.md`, project `README.md`, and implementation tickets.
**Scope:** PID Topic 3B, open-field irrigation (Topik 3 Varian B).

This matrix records whether the current requirements baseline represents each
provided grading criterion. A match means the requirement is specified, not
implemented or demonstrated.

## Rubric

| Rubric criterion | SPEC / project mapping | Assessment |
|---|---|---|
| Progress milestones W1 (7), W3 (8), and W5 (10) | Rubric points to milestone items in `README.md`; the current project README only contains the project name and member entry notes. | **Gap:** the required W1/W3/W5 item lists and their evidence are not present in the supplied project README. Obtain the milestone checklist before claiming progress-rubric coverage. |
| Core stack runs using `docker compose up`; core services, minimum scale, and dirty-data handling work | SPEC §§3, 6, 7, 16, 17.1–17.2; TICKET-007 and TICKET-024. SPEC documents `docker compose up --build`. | **Specified, not demonstrated.** The README/run command should be reconciled with the rubric's exact command and tested on a clean environment. Minimum devices and data-quality outcomes are specified. |
| Signature challenge: topic acceptance criteria are met and demoable | `TOPIK-3.md`, Varian B; SPEC §§10–12 and 17.4, 17.7; TICKET-015–018, 020–024. | **Partially represented.** The ET/water-balance/advisory/rain-delay concepts appear in SPEC, but topic-specific realistic daily telemetry patterns are not explicit and have no demonstrated evidence. |
| Reproducible on lecturer's computer without manual repair | SPEC §§2.3, 16–17.5; TICKET-007 and TICKET-024. | **Specified, not demonstrated.** Requires clean-environment Compose and full workflow evidence. |
| Report: architecture, data-quality findings, clarity, and AI disclosure | SPEC §17.7; TICKET-025. | **Specified for later delivery, not produced.** Report evidence and data-supported findings remain pending. |
| Presentation/demo: simulator-to-dashboard flow, duration, and video | SPEC §17.7; TICKET-025. | **Partially represented.** Simulator-to-dashboard demonstration and video are listed; an explicit duration target from the rubric was not supplied. |
| Individual contribution: Git commit, reflection, and oral explanation/modification | SPEC §17.6–17.7; TICKET-006 and TICKET-025. | **Partially represented.** Individual contribution evidence and reflections are required; the commit minimum and oral modification criterion are not explicit. Student IDs and individual confirmations remain unprovided. |
| Optional bonus, up to 5 points | Rubric bonus examples. | **Optional, out of required scope.** No bonus feature is assumed or implemented by this review. |

## Topic 3 — Varian B

| Topic requirement | SPEC / ticket mapping | Assessment |
|---|---|---|
| 12 soil sensors, 2 weather stations, and 6 valves with listed measurements and units | SPEC §§4.1, 5.3, 17.1; TICKET-001, 009–010. | **Counts and measurement semantics match.** The SPEC defines two soil sensors and one valve per each of six zones, plus two shared weather stations. Physical soil depth assignment remains unspecified. |
| At least 20 devices with realistic daily patterns, including day/night weather and gradual soil drying followed by rain/irrigation recovery | SPEC §§4.1, 6.1–6.3, 17.1; TICKET-009–010. | **Counts match; behavior gap.** SPEC specifies 20 devices and deterministic simulation, but not the required temporal/physical correlations. PR #3 currently provides range-only sampling, not these patterns. |
| Signature irrigation recommendation follows water-balance rules, is traceable, and has cooldown/non-repetition behavior | SPEC §§11–12, 14.2, 17.4; TICKET-016–018, 020–024. | **Concept specified; behavior not demonstrated.** SPEC includes deficit-based advisory recommendations, lifecycle evidence, and re-arming; tests and end-to-end trace are still required. |
| Streaming KPIs and alerts; total irrigation per block | SPEC §§9, 12.3, 14.2, 15, 17.3; TICKET-014, 018, 020–024. | **Specified, not demonstrated.** The windows, alerts, measured delivery, and historical per-zone water queries are required; integration evidence is pending. |
| Warehouse answers abnormal-zone frequency and recommendations/water per zone per day | SPEC §14.2; TICKET-020–022. | **Specified as questions; not implemented.** Required facts, queries, and verified results remain pending. |
| DQ report explains handling of timestamp formats and impossible values, with counts | SPEC §§5.1, 7, 17.2, 17.6; TICKET-011, 019, 021, 024–025. | **Specified, not demonstrated.** Required injected/detected/handled accounting exists in SPEC; the report and measured counts are still pending. |

## Discrepancies and follow-up

1. **Milestone evidence:** request the W1/W3/W5 checklist referenced by the
   rubric; it is absent from the project README currently available.
2. **Simulation realism:** propose adding the topic's day/night and soil
   moisture response patterns to the requirements and TICKET-010 acceptance
   criteria. Do not treat PR #3's independent range sampler as satisfying this.
3. **Sensor depths:** Topik 3 lists soil sensors at 10/30/60 cm, while SPEC
   requires two soil sensors per zone (12 total) and does not specify their
   depth assignments. Counts can match, but depth coverage and per-zone mapping
   need clarification in the approved configuration.
4. **Clean-start command:** align README instructions and validation with the
   rubric's `docker compose up` wording as well as SPEC's `docker compose up
   --build`.
5. **Contribution evidence:** add explicit commit-history and oral
   explanation/modification evidence to the delivery checklist if the project
   owner confirms these rubric details.
6. **Independent review:** TICKET-005 requires a second team member to review
   this matrix. That review has not yet occurred. No SPEC amendment or rubric
   scope change is approved by this document.
