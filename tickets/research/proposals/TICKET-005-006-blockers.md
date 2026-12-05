# TICKET-005 and TICKET-006 — Requirements and roster status

> **STATUS RECORD ONLY.** This note does not change owner assignments,
> dependencies, or SPEC. No ticket is declared complete.

## TICKET-005 — Official lecturer rubric audit

**Status: BLOCKED ON SOURCE ACCESS.** The coordinator confirms that the
official lecturer rubric exists as `RUBRIK.md` in the course materials. The
current workspace does not contain `RUBRIK.md` or `TOPIK-3.md`; the available
project `README.md` alone is not enough to verify the rubric. The coordinator
identified the local Downloads folder as the location of `OUTPUT.md`; this
Linux environment has `HOME=/root` but no accessible `/root/Downloads`
directory, so that source could not be read here. Consequently, no rubric
content has been inferred or audited.

**Needed to unblock:** make the authoritative `RUBRIK.md` and `TOPIK-3.md`
available at known paths (and attach `OUTPUT.md` or mount its Downloads
directory). Then map every rubric requirement to SPEC sections,
identify gaps/conflicts, and obtain team approval for any proposed scope
change.

**Until unblocked:** do not infer missing grading requirements, claim rubric
compliance, amend SPEC, or treat rubric-dependent acceptance as complete.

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

This note records the current source-access and roster inputs for TICKET-005
and TICKET-006. It does not change `tickets/README.md` owner or dependency
content.
TICKET-004 remains outside scope; its existing proposal in PR #4 is neither
duplicated nor modified.

- [TICKET-005](../../TICKET-005.md)
- [TICKET-006](../../TICKET-006.md)
- [SPEC.md](../../../SPEC.md), §18, open decisions 5 and 6.
