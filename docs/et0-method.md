# FAO-56 ET0 Calculation Contract

**Status:** Coordinated project contract; verification and team approval of
TICKET-003 remain outstanding, and **DR-16 remains OPEN**.

This document records the FAO-56 decisions selected by the project coordinator.
It does not approve implementation or mark TICKET-003 complete. TICKET-015 must
not begin until the acceptance criteria and test vectors are reviewed.

## 1. Scope and result distinction

The Penman-Monteith reference surface is hypothetical grass. This contract
calculates reference evapotranspiration (`ET0`), never maize crop
evapotranspiration (`ETc`). Crop demand remains:

```text
ETc = Kc * ET0
```

The two time steps are independent:

| Result | Formula | Unit | Meaning |
|---|---|---|---|
| Hourly provisional | FAO-56 Eq. 53 | mm/hour | Qualifying completed local-hour values |
| Daily final | FAO-56 Eq. 6 | mm/day | Independently calculated complete local-day value |

An hourly sum must never be used as the daily final value.

## 2. Authoritative basis

- FAO Irrigation and Drainage Paper 56, Chapter 2, reference surface:
  https://www.fao.org/4/X0490E/x0490e06.htm
- FAO-56 Chapter 3, meteorological data and equations:
  https://www.fao.org/4/X0490E/x0490e07.htm
- FAO-56 Chapter 4, Eqs. 6 and 53–54 and worked Examples 18–19:
  https://www.fao.org/4/X0490E/x0490e08.htm

FAO-56 is authoritative for the PM equations. The items below marked "project
decision" are operational choices for this simulator, not claims that FAO-56
prescribes one telemetry aggregation or configuration.

## 2.1 Project decisions versus configuration

Project-decided items:

- Daily humidity is operationally aggregated as 1 Hz daily `RHmean`.
- Hourly humidity is the arithmetic mean of valid hourly samples.
- `solar_wm2` is an interval-mean W/m² observation.
- Event timestamps remain UTC and local grouping uses `Asia/Jakarta`.
- The timezone-centre longitude is `Lz=105°E` (`255°W` in FAO convention).
- Nighttime `Rs/Rso` is carried from a valid daytime period 2–3 hours before
  sunset; missing carry-forward data fails the night-hour calculation.
- Missing/invalid inputs are never estimated or zero-filled.
- The 90% coverage threshold and status precedence are retained.
- Daily and hourly values use their respective FAO-56 equations independently.

Configuration/override items:

- `Lm` is mandatory station configuration. The demo default is `112.63°E`,
  or `247.37°W` in FAO degrees-west convention. It may be overridden per station.
- The default longitude is a simulation configuration, not a real-station
  measurement or claim that the station is physically at that coordinate.
- The selected nighttime ratio, when available, is carried forward by project
  policy; its valid reference period is configuration-verifiable.

## 3. Site constants

At the currently specified site:

| Constant | Candidate value | Source/status |
|---|---:|---|
| Latitude | -7.9666 degrees | SPEC §4.2 |
| Elevation | 500 m | SPEC §4.2 |
| Wind height | 2 m | SPEC §4.2 |
| Pressure P | 95.52765 kPa | FAO Eq. 7 |
| Psychrometric constant gamma | 0.0635259 kPa/degC | FAO Eq. 8 |

Atmospheric pressure uses:

```text
P = 101.3 * ((293 - 0.0065 * z) / 293)^5.26
gamma = 0.000665 * P
```

Wind requires no height conversion if the station metadata confirms a 2 m
measurement. Candidate implementation: reject the period if metadata indicates
a wind height other than 2 m rather than guessing a correction.

## 4. Daily final FAO-56 procedure

Required derived inputs:

- Daily `Tmax`, `Tmin`, and `Tmean = (Tmax + Tmin)/2`, degC
- Daily mean actual vapor pressure `ea`, kPa
- Daily mean 2 m wind `u2`, m/s
- Daily shortwave radiation `Rs`, MJ m^-2 day^-1
- Net radiation `Rn`, MJ m^-2 day^-1
- Elevation `z`, latitude `phi`, and day of year `J`

### Daily formula

```text
e0(T) = 0.6108 * exp(17.27 T / (T + 237.3))
es = (e0(Tmax) + e0(Tmin)) / 2
Delta = 4098 * e0(Tmean) / (Tmean + 237.3)^2
G = 0
Rn = Rns - Rnl

ET0 = [0.408 * Delta * (Rn - G)
       + gamma * (900 / (Tmean + 273)) * u2 * (es - ea)]
      / [Delta + gamma * (1 + 0.34 * u2)]
```

The result is in mm/day.

### Project telemetry mappings

1. `Tmax` and `Tmin`: maximum/minimum valid 1 Hz temperature in the local day.
   `Tmean` is `(Tmax + Tmin)/2`, not the mean of all one-second values.
2. Daily humidity: calculate arithmetic/time-weighted `RHmean` from valid,
   deduplicated 1 Hz `humidity_pct` samples for the local day. This
   project-defined daily RHmean is used in FAO-56 Eq. 19:
   `ea = es × RHmean / 100`.
   This is an operational definition for the 1 Hz simulator telemetry; it is
   not a claim that FAO-56 defines RHmean as the mean of all sub-daily samples.
3. Wind: arithmetic mean of valid, deduplicated 2 m interval wind observations.
4. Solar: integrate each interval-mean `solar_wm2` reading:
   `Rs[MJ/m2] += solar_wm2 * interval_duration_seconds / 1,000,000`.
5. Net radiation: calculate `Rn = Rns - Rnl` as FAO Eqs. 37–40.
   This is because the station supplies solar radiation, not directly `Rn`.

The interval-mean solar assumption is explicit simulator configuration. It
must not be interpreted as a claim about a real instrument's response.

## 5. Hourly provisional FAO-56 procedure

Required inputs for each completed local hour:

- Mean hourly temperature `Thr`, degC
- Mean hourly relative humidity `RHhr`, percent
- Mean hourly 2 m wind `u2`, m/s
- Hourly shortwave radiation `Rs`, MJ m^-2 hour^-1
- Net radiation `Rn`, MJ m^-2 hour^-1
- Hourly soil heat flux `G`, MJ m^-2 hour^-1

### Hourly formula

```text
e0(Thr) = 0.6108 * exp(17.27 * Thr / (Thr + 237.3))
Delta = 4098 * e0(Thr) / (Thr + 237.3)^2
ea = e0(Thr) * RHhr / 100

ET0 = [0.408 * Delta * (Rn - G)
       + gamma * (37 / (Thr + 273)) * u2 * (e0(Thr) - ea)]
      / [Delta + gamma * (1 + 0.34 * u2)]
```

The result is in mm/hour.

### Project telemetry and radiation mapping

1. `Thr`, `RHhr`, and `u2`: arithmetic means of valid, deduplicated one-second
   interval observations in the local hour. `RHhr` is the arithmetic mean of
   valid hourly humidity samples, and `ea` uses Eq. 54:
   `ea = e0(Thr) × RHhr / 100`.
2. `Rs`: sum valid interval-average solar readings in MJ m^-2 hour^-1.
3. If `Rn` is derived, use FAO hourly extraterrestrial-radiation equations,
   solar-time correction, `Rns = 0.77 Rs`, and Eq. 39 for `Rnl`.
4. Use `G = 0.1 Rn` in daylight and `G = 0.5 Rn` at night.
5. At nighttime, carry forward a valid `Rs/Rso` value from a daylight period
   approximately 2–3 hours before sunset. If no valid daytime reference ratio
   is available, mark the night hour `INVALID_REQUIRED_INPUTS` and emit no ET0.
   The project does not use climate-class approximations as a numeric fallback.

### Hour and day boundaries

Candidate project boundary:

- Convert each event timestamp to `Asia/Jakarta` before assigning an interval.
- A one-second message at timestamp `t` represents `(t - 1 second, t]`.
- Assign the interval to the local hour of its end timestamp `t`.
- For example, the complete 14:00–15:00 hour contains timestamps
  `t in (14:00:00, 15:00:00]`, comprising exactly 3,600 distinct 1-second
  intervals. Timestamp `14:00:00` belongs to the 13:00–14:00 hour.
- Assign a complete local day `D` to end timestamps
  `t in (D 00:00:00, (D + 1) 00:00:00]`, comprising exactly 86,400 distinct
  1-second intervals. Timestamp `(D + 1) 00:00:00` represents the final
  interval ending at midnight and belongs to day `D`, not to day `D + 1`.
- Hourly and daily windows close only after their final interval timestamp
  has elapsed. No neighboring interval may be extended into a missing interval.
- At a configured cadence different from 1 second, use
  `interval_duration_seconds` to form `(t - duration, t]`, while the project
  cadence defaults and expected counts above remain 3,600/hour and
  86,400/day.

These rules implement the half-open interval convention in SPEC §5.2 and avoid
assigning a boundary timestamp to both adjacent hours or days.

Project solar-time decisions:

- Preserve event timestamps in UTC and convert to `Asia/Jakarta` only for
  local-hour/day grouping.
- Use timezone-centre longitude `Lz=105°E`, represented as `255°W` in FAO
  degrees-west convention.
- `Lm` is mandatory per-station configuration. The simulation default is
  `112.63°E`, represented as `247.37°W` in FAO convention, and may be overridden.
- This default is an explicit demo configuration, not a real-site measurement.

## 6. Coverage and missing inputs

The SPEC already defines 90% valid/deduplicated interval coverage:

| Period | Expected | Minimum valid | Rejection threshold |
|---|---:|---:|---|
| Local hour | 3,600 | 3,240 | 3,239 or fewer |
| Local day | 86,400 | 77,760 | 77,759 or fewer |

Coverage is independent for each required input. Duplicates, missing, invalid,
quarantined, stale, and beyond-watermark intervals do not count as valid.

Project status precedence:

1. `INVALID_REQUIRED_INPUTS` if a required physical input is invalid under
   SPEC hard bounds, is missing/has no valid-derived value, or a required
   derived value cannot be formed.
2. `INCOMPLETE_COVERAGE` if all required inputs are physically valid but at least
   one variable is below 90% coverage.
3. No numeric ET0 value and no fallback.

Missing weather must not be filled with zero, interpolated, or estimated.
The project uses no FAO missing-data estimation fallback. Missing/invalid
required inputs are explicitly preserved as DQ gaps and cause the failure
statuses defined below.

## 7. Reference vectors

These values are independently checked. Project acceptance tolerances below
compare unrounded values and are reproducibility thresholds, not FAO-56
tolerances or agronomic accuracy claims. Displayed values use at most six
decimal places.

### Daily vector: FAO-56 Example 18

Inputs:

- `Tmax=21.5 C`, `Tmin=12.3 C`
- `RHmax=84%`, `RHmin=63%`
- wind `10 km/h` at 10 m
- sunshine `n=9.25 h`
- latitude `50.80 deg N`, elevation `100 m`, day `J=187`

Independent results:

| Intermediate | Candidate result |
|---|---:|
| P, gamma | 100.123508 kPa, 0.066582133 kPa/degC |
| u2 | 2.0776419 m/s |
| Delta | 0.122112658 kPa/degC |
| es, ea | 1.99748556 kPa, 1.40862380 kPa |
| Ra, N | 41.0883756, 16.1046117 |
| Rs, Rso | 22.0720516, 30.8984584 MJ m^-2 day^-1 |
| Rns, Rnl | 16.9954797, 3.71229457 MJ m^-2 day^-1 |
| Rn | 13.2831852 MJ m^-2 day^-1 |
| **ET0** | **3.88025945 mm/day** |

FAO publishes 3.88 mm/day. Project tolerance: **±0.02 mm/day**, compared using
the unrounded result `3.88025945 mm/day`; display at no more than six decimals.

### Hourly daylight vector: FAO-56 Example 19

Inputs:

- `Thr=38 C`, `RHhr=52%`, `u2=3.3 m/s`
- `Rs=2.450 MJ m^-2 hour^-1`
- elevation `8 m`, latitude `16.22 deg N`, day `J=274`
- local 14:00–15:00, `Lz=15 deg W`, `Lm=16.25 deg W`

Independent results:

| Intermediate | Candidate result |
|---|---:|
| Sc | 0.188941574 h |
| w1, w2 | 0.551245858, 0.813045245 rad |
| Ra, Rso | 3.54333513, 2.65806828 MJ m^-2 hour^-1 |
| P, gamma | 101.2054706 kPa, 0.067301638 kPa/degC |
| Delta, e0, ea | 0.358203252, 6.62475762, 3.44487396 kPa |
| Rns, Rnl | 1.88650000, 0.137286602 MJ m^-2 hour^-1 |
| Rn, G | 1.74921340, 0.174921340 MJ m^-2 hour^-1 |
| **ET0** | **0.626923979 mm/hour** |

FAO publishes 0.63 mm/hour. The independent result is retained as
`0.626924 mm/hour` for six-decimal display and `0.626923979 mm/hour` for
unrounded numerical comparison. Project tolerance: **±0.01 mm/hour**.

### Hourly night vector

Inputs:

- `Thr=28 C`, `RHhr=90%`, `u2=1.9 m/s`
- elevation `8 m`
- nighttime `Rs/Rso=0.8`

Independent results:

| Intermediate | Candidate result |
|---|---:|
| e0, ea | 3.77993036, 3.40193733 kPa |
| Delta | 0.220080342 kPa/degC |
| Rnl | 0.100328274 MJ m^-2 hour^-1 |
| Rn, G | -0.100328274, -0.050164137 MJ m^-2 hour^-1 |
| **ET0** | **0.004343702 mm/hour** |

FAO publishes 0.00 after display rounding. The independent result is retained
as `0.004344 mm/hour` for six-decimal display and `0.004343702 mm/hour` for
unrounded numerical comparison. Project tolerance: **±0.01 mm/hour**,
applied to the unrounded value. Negative net radiation is not silently clamped
unless the team later approves a separate rule.

## 8. Status and no-fallback vectors

| Vector | Valid coverage/inputs | Expected status | Numeric ET0 |
|---|---|---|---|
| Hour exactly at threshold | 3,240/3,600 for every required input | Qualify hourly ET0 | Formula result permitted |
| Hour one interval below | 3,239/3,600 for one required input | `INCOMPLETE_COVERAGE` | No numeric fallback |
| Day exactly at threshold | 77,760/86,400 for every required input | Qualify final daily ET0 | Formula result permitted |
| Day one interval below | 77,759/86,400 for one required input | `INCOMPLETE_COVERAGE` | No numeric fallback |
| One physically invalid required field | Independent of coverage count | `INVALID_REQUIRED_INPUTS` | No numeric fallback |
| Missing required variable | Variable has no valid-derived value | `INVALID_REQUIRED_INPUTS` | No zero or interpolated value |
| Night hour | No valid daytime carry-forward ratio from 2–3 hours before sunset | `INVALID_REQUIRED_INPUTS` | No numeric fallback |

An implementation must not emit a plausible ET0 for any row above marked as
having no numeric fallback.

The coordinator decisions above close the contract points for DR-16. DR-16
still remains OPEN until the team completes acceptance review and explicitly
approves the ticket and vectors. TICKET-003 is not complete merely because this
documentation has been updated.

## 9. Remaining review and approval gates

The following are already decided for project contract purposes; they still
require acceptance review:

1. confirm the daily/hourly humidity definitions and Eq. 19/Eq. 54 transcription;
2. confirm interval-mean solar integration and unit conversion;
3. confirm `Lm` override behavior and the demo default without treating it as
   a real-world measurement;
4. confirm nighttime carry-forward behavior and failure status;
5. confirm missing/invalid precedence and no-fallback behavior;
6. confirm unrounded test comparison and display/tolerance rules;
7. approve synchronized `SPEC.md` contract text and DR-16 status.

Until team approval, DR-16 remains OPEN and TICKET-015 remains blocked.
