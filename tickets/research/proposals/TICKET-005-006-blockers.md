# TICKET-005 and TICKET-006 — Requirements and roster status

> **STATUS RECORD ONLY.** This note does not change owner assignments,
> dependencies, or SPEC. No ticket is declared complete.

## TICKET-005 — Official lecturer rubric audit

**Status: REVIEW DRAFT; independent review pending.** The project owner
provided `RUBRIK.md` and `TOPIK-3.md`. A requirement-to-SPEC mapping and
discrepancy list is recorded in [`docs/assignment-compliance.md`](../../../docs/assignment-compliance.md).
The matrix identifies missing W1/W3/W5 checklist inputs, realistic simulator
patterns and soil-depth mapping that are not explicit in the current SPEC, and
rubric evidence that remains untested.

**Remaining work:** a second team member must compare the matrix against the
source files, and the project owner/team must approve any proposed SPEC or
ticket changes. The supplied files do not include the W1/W3/W5 milestone
checklist referenced by the rubric. No new grading requirement is silently
added to SPEC or treated as implemented.

## TICKET-006 — Student identifiers and member confirmation outstanding

**Status: PARTIALLY UNBLOCKED; REMAINING INPUTS BLOCKED.** The three members
and their capability areas are known:

| Member | Confirmed capability areas supplied |
|---|---|
| Akbar Bintang Kusuma | Backend/integration, MQTT/Kafka, architecture |
| Purnama Ramadhansyah | Spark, streaming, irrigation/water balance, FAO-56, alerts |
| Gandung Bisma Alvareza | Database/persistence, ETL/Airflow, warehouse/Grafana |

The remaining inputs are each member's student identifier and explicit
availability/confirmation. Previously agreed ticket ownership remains
unchanged; this correction does not reassign any ticket.

**Until unblocked:** do not invent student identifiers or member
confirmations, or mark the ticket complete. Preserve existing owner fields
and assignments.

## Scope and references

This note records current review and roster inputs for TICKET-005 and
TICKET-006. It does not change `tickets/README.md` owner or dependency content.
TICKET-004 remains outside scope; its existing proposal in PR #4 is neither
duplicated nor modified.

- [TICKET-005](../../TICKET-005.md)
- [TICKET-006](../../TICKET-006.md)
- [SPEC.md](../../../SPEC.md), §18, open decisions 5 and 6.
