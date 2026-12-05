# TICKET-005 — Verify lecturer rubric against SPEC

- **Status:** Self-reviewed draft; unresolved evidence gaps remain explicit
- **Milestone:** M0 — Decisions
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§2, 17–18; Open Decision 5
- **Blocked by:** Access to the official assignment specification/rubric

## Objective

Check the SPEC against the official assignment materials supplied to the project and identify any additional mandatory grading requirements without inferring missing material.

## Scope and boundaries

- Review the supplied `RUBRIK.md` and `TOPIK-3.md`; record unavailable checklist/source material.
- Create a requirement-to-SPEC compliance matrix and list missing/contradictory items.
- Record implementation assumptions separately from official rubric requirements.
- Do not infer lecturer requirements or implement additions.

## Expected files

- `docs/assignment-compliance.md`
- `SPEC.md` only for source-backed requirements or explicitly labeled owner-authorized assumptions

## Acceptance criteria

- Every official rubric line is mapped to a SPEC section or marked as a gap.
- Any discrepancy is explicitly presented to the team.
- Scope changes are approved before implementation tickets are treated as complete.

## Testing / validation

- Project owner authorized self-review without a second member on 2026-12-05; verify each supplied row directly against the source files.
- Verify no rubric row is omitted or represented by an untestable proxy.

## Definition of Done

- Official materials are available and reviewed, or the access blocker is explicitly recorded.
- No missing W1/W3/W5 item list or other unavailable requirement is invented.
- No code is written.
