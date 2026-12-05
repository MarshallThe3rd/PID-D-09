# TICKET-005 and TICKET-006 — Requirements and roster status

> **STATUS RECORD.** The project owner authorized self-review and technical
> implementation decisions on 2026-12-05. This note does not change ticket
> owners or invent missing team/rubric inputs.

## TICKET-005 — Official lecturer rubric audit

**Status: SELF-REVIEWED; implementation evidence pending.** The project owner
provided `RUBRIK.md` and `TOPIK-3.md`. Each supplied criterion was checked
against the source documents and mapped in
[`docs/assignment-compliance.md`](../../../docs/assignment-compliance.md).
The W1/W3/W5 item checklist referenced by the rubric is absent from the
provided README/materials, so progress-item scoring remains unverifiable.
Realistic simulator behavior and sensor-depth mapping are now documented as
owner-authorized simulation assumptions in SPEC §18; their implementation
and test evidence remain pending.

**Remaining work:** do not claim milestone scoring until the missing checklist
is supplied. No unprovided grading requirement, numeric demo duration, or
lecturer approval is inferred. Implementation status is tracked separately
from this requirements review.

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
TICKET-006. It does not change `tickets/README.md` owner assignments. The
event-time decision is now recorded by TICKET-004 and SPEC §18.

- [TICKET-005](../../TICKET-005.md)
- [TICKET-006](../../TICKET-006.md)
- [SPEC.md](../../../SPEC.md), §18, external rubric and roster inputs.
