# TICKET-003 — FAO-56 calculation contract proposal

> **UNAPPROVED PROPOSAL — DR-16 remains OPEN.** This research does not amend
> `SPEC.md`, approve project input transformations or tolerances, close
> TICKET-003, or authorize production ET₀ code.

## Established method evidence

FAO-56 Chapter 4 specifies distinct Penman–Monteith procedures:

- Daily final ET₀ uses Eq. 6 and daily meteorological inputs, reporting
  mm/day. Daily soil heat flux may generally be set to zero for the reference
  grass procedure.
- Hourly provisional ET₀ uses Eq. 53 (with hourly vapor-pressure treatment in
  Eq. 54), reporting mm/hour. Hourly `G` is not generally zero: FAO-56 gives
  `G = 0.1 Rn` for daylight and `G = 0.5 Rn` at night.
- The final daily value must be independently calculated from daily inputs;
  it is not a copy of the sum of provisional hourly values.
- ET₀ is for the standardized reference grass, not maize ETc. SPEC §10.4 keeps
  the separate `ETc = Kc × ET₀` step.

Primary references: [FAO-56 Chapter 3](https://www.fao.org/4/X0490E/x0490e07.htm)
and [Chapter 4](https://www.fao.org/4/X0490E/x0490e08.htm). Detailed equation
transcription, unit steps, and worked examples are in
[TICKET-003-FAO56-review.md](../TICKET-003-FAO56-review.md).

## Project mapping choices still requiring approval

The project has one-second `air_temp_c`, `humidity_pct`, `wind_ms`, and
`solar_wm2` records, 500 m elevation, wind at 2 m, and local `Asia/Jakarta`
calendar boundaries (SPEC §§4.2, 5.2–5.3, 10). These facts do not fully define
the meteorological aggregates required by FAO-56.

| Question | Evidence / constraint | Unapproved decision needed |
|---|---|---|
| Hourly ET₀ | FAO Eq. 53 requires hourly mean temperature, RH-derived `ea`, 2 m wind, hourly `Rn` and `G`. | Define valid interval aggregation and hourly boundary semantics; follow the hourly formula, not daily constants. |
| Daily ET₀ | FAO Eq. 6 requires `Tmax`, `Tmin`, mean temperature, daily `ea`, `u2`, and daily `Rn`; daily `G=0` is the usual reference-grass approximation. | Specify daily aggregates and the actual-vapor-pressure method. High-frequency mean RH does not automatically define FAO's daily `RHmean` or Eq. 17 inputs. |
| Solar radiation | `solar_wm2` is power flux, not interval energy or net radiation. If it is an interval mean, energy per interval is `W/m² × seconds / 1,000,000` in `MJ/m²`, then integrate valid intervals. | Confirm instantaneous versus interval-mean sensor semantics, integration, coverage accounting, and how `Rn` is derived. |
| Location/time | Hourly extraterrestrial radiation uses latitude, day, longitude, time-zone centre, and solar-time correction. Latitude and elevation are in SPEC; weather-station longitude is absent. | Supply/approve station longitude and UTC-to-`Asia/Jakarta` standard-clock conversion. 105°E is the UTC+7 zone-centre meridian, not a substitute for site longitude. |
| Missing data | FAO discusses estimating missing climate variables, but does not define this project's one-second interval denominator or 90% threshold. SPEC requires 90% coverage and no numeric ET₀ for incomplete inputs. | Define observed/estimated/unavailable provenance and whether any FAO missing-data estimation is permitted; preserve SPEC's explicit no-fallback result when coverage fails. |
| Tolerances | FAO worked examples are rounded for publication; they do not prescribe software acceptance tolerances. | Approve reference vectors and explicit comparison tolerances before TICKET-015. |

Do not treat the project's 90% threshold as an FAO rule. Per SPEC §10, coverage
is evaluated independently for required inputs and an incomplete period must
not emit a plausible numeric ET₀ fallback.

## Candidate reference vectors (not approved)

The existing FAO-56 research note independently evaluated worked examples.
The following are candidate regression vectors; they are not yet project
acceptance criteria:

| Time scale / source | Candidate expected value | Candidate tolerance |
|---|---:|---:|
| Daily FAO-56 Example 18 | `3.8802594471 mm/day` (published as about `3.9`) | ±`0.02 mm/day` |
| Hourly daylight, Example 19 | `0.6269254495 mm/hour` (published as `0.63`) | ±`0.01 mm/hour` |
| Hourly nighttime, Example 19 | `0.0043442575 mm/hour` (published as `0.00`) | ±`0.01 mm/hour`; compare unrounded value before display rounding |

The inputs and intermediate calculations are documented in
[TICKET-003-FAO56-review.md](../TICKET-003-FAO56-review.md), which cites the
specific FAO-56 equations and examples. These vectors test formula
transcription; they do not validate the project's unresolved sensor mapping,
Malang longitude, aggregation, coverage, or estimation policy.

## Approval checklist and downstream boundary

Before TICKET-003 can be marked complete, approve:

1. Hourly and daily input aggregation and vapor-pressure transformations.
2. Solar interval semantics, integration, net-radiation treatment, and
   longitude/solar-time configuration.
3. Observed versus estimated inputs and incomplete-coverage behavior.
4. The three vector values and tolerances, plus invalid/incomplete vectors
   proving that no numeric fallback is emitted.

Until then DR-16 remains OPEN, and TICKET-015 is not independently testable as
specified by TICKET-003. This proposal is limited to TICKET-003 and does not
revise the separate event-time decision/TICKET-004 proposal.

## References

- [TICKET-003](../../TICKET-003.md), [SPEC.md](../../../SPEC.md), §§4.2,
  5.2–5.3, 10, and 18.
- [Detailed FAO-56 research and vectors](../TICKET-003-FAO56-review.md).
- [Earlier source research](../TICKET-002-003-source-research.md).
- [FAO-56 Chapter 3 — Meteorological data](https://www.fao.org/4/X0490E/x0490e07.htm).
- [FAO-56 Chapter 4 — Determination of ETo](https://www.fao.org/4/X0490E/x0490e08.htm).
