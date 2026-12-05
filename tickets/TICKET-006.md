# TICKET-006 — Record team capabilities and allocate owners

- **Status:** Partially unblocked; student identifiers and explicit member confirmations remain outstanding
- **Milestone:** M0 — Team setup
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§17.7, 18, 20
- **Blocked by:** Student identifiers and explicit availability/confirmation from all three members

## Objective

Record the three-member roster and allocate the approved ticket work fairly so individual contributions are visible and explainable.

## Scope and boundaries

- Gather each member's preferred area, relevant experience, availability, and student identifier through the team.
- Assign ticket owners only after reviewing capabilities and workload.
- Preserve cross-review and meaningful contribution by all three members.
- Do not invent names or assign a member based on placeholder lanes.

## Expected files

- `tickets/README.md` (owner column/assignment updates)
- `docs/team-contributions.md` (approved responsibility matrix)

## Acceptance criteria

- All three members are represented accurately and confirm their assignments.
- Each member owns visible implementation/review work; no work is attributed to absent members.
- Critical-path tickets have an owner and review partner before implementation begins.

## Testing / validation

- Team reviews and approves the allocation.
- Check that no member is overloaded or left without explainable contribution.

## Definition of Done

- Names, identifiers, capabilities, assignments, and review partners are confirmed.
- If roster information is still unavailable, ticket remains blocked and no assignments are fabricated.
