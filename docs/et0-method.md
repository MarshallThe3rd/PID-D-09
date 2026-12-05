# FAO-56 ET₀ calculation contract

**Status:** implementation decision, authorized 2026-12-05.
**Method version:** `fao56-pm-hourly-daily-v1`.

This contract computes reference evapotranspiration (ET₀), not crop
evapotranspiration. Crop ET remains `ETc = Kc * ET0` under SPEC §10.4.
Hourly provisional and daily final values are calculated independently.

## Authoritative method

Use the FAO Penman–Monteith method in Allen et al., *Crop
Evapotranspiration—Guidelines for Computing Crop Water Requirements*, FAO
Irrigation and Drainage Paper 56 (1998):

- [Chapter 3 — Meteorological data](https://www.fao.org/4/X0490E/x0490e07.htm)
- [Chapter 4 — Determination of ETo](https://www.fao.org/4/X0490E/x0490e08.htm)

The project has temperature, relative humidity, wind speed, and incoming solar
irradiance, plus the configured site latitude/elevation and sensor height.
Missing or invalid required inputs do not fall back to another ET₀ method.

## Shared equations and input normalization

Saturation vapour pressure (FAO-56 Eq. 11), with temperature `T` in °C:

```text
e°(T) = 0.6108 * exp(17.27 * T / (T + 237.3))  [kPa]
```

Slope of the saturation-vapour-pressure curve (Eq. 13):

```text
Delta(T) = 4098 * e°(T) / (T + 237.3)^2  [kPa/°C]
```

Atmospheric pressure and psychrometric constant at elevation `z` in metres
(Eqs. 7–8):

```text
P = 101.3 * ((293 - 0.0065*z) / 293)^5.26  [kPa]
gamma = 0.000665 * P  [kPa/°C]
```

Wind measured at height `z_w > 2 m` is converted to 2 m (Eq. 47):

```text
u2 = uz * 4.87 / ln(67.8*z_w - 5.42)  [m/s]
```

At the project default `z_w = 2 m`, `u2 = uz`. Radiation is integrated from
interval-mean `solar_wm2`:

```text
Rs_MJ_m2 = sum(solar_wm2 * interval_duration_seconds) / 1,000,000
```

Use the station's `Asia/Jakarta` local date/hour to calculate Julian day and
solar-time geometry. Daily extraterrestrial radiation uses FAO-56 Eq. 21;
hourly-period extraterrestrial radiation uses Eq. 28. Clear-sky radiation is
`Rso = (0.75 + 2e-5*z) * Ra`. Net shortwave radiation is
`Rns = 0.77 * Rs`. Net radiation is `Rn = Rns - Rnl`. The FAO-56 Eq. 39
longwave term uses the measured/derived vapour pressure and `Rs/Rso`
cloudiness factor. A nighttime hourly factor uses that station's valid
`Rs/Rso` from 2–3 hours before sunset, as specified by FAO-56; no arbitrary
nighttime replacement is made.

## Hourly provisional ET₀

For each completed local hour, calculate hourly `Tmean`, arithmetic mean RH,
mean 2 m wind, and integrated solar energy from valid deduplicated intervals.
Then:

```text
ea = e°(Tmean) * RHmean / 100
G = 0.1 * Rn  during daylight
G = 0.5 * Rn  during nighttime

ET0_hour =
  [0.408*Delta*(Rn-G)
   + gamma*(37/(Tmean+273))*u2*(e°(Tmean)-ea)]
  / [Delta + gamma*(1 + 0.34*u2)]
```

This is FAO-56 Eq. 53 and returns mm/hour. Preserve the signed raw result;
irrigation-demand ET₀ is `max(0, raw_result)` to avoid negative crop demand
from nighttime condensation energy terms. The adjustment does not turn an
invalid or incomplete hour into a valid zero.

## Daily final ET₀

Calculate once per completed `Asia/Jakarta` local day from valid daily
aggregates; never copy/sum the hourly provisional values as the official daily
result:

```text
Tmean = (Tmax + Tmin) / 2
es = (e°(Tmax) + e°(Tmin)) / 2
ea = (e°(Tmin)*RHmax + e°(Tmax)*RHmin) / 200
G = 0

ET0_day =
  [0.408*Delta(Tmean)*(Rn-G)
   + gamma*(900/(Tmean+273))*u2*(es-ea)]
  / [Delta(Tmean) + gamma*(1 + 0.34*u2)]
```

This is FAO-56 Eq. 6 and returns mm/day. Daily net radiation uses integrated
daily solar energy and daily FAO-56 radiation equations. Preserve the signed
raw result and expose no negative irrigation-demand ET₀.

## Coverage and failure behavior

At the default 1 Hz rate, each required weather variable needs at least 3,240
valid deduplicated intervals per hour and 77,760 per local day. Evaluate each
variable independently; do not pool coverage across variables, devices, or
zones. Missing or invalid input is never replaced with zero, a neighboring
value, an hourly-to-daily extrapolation, or an alternate ET₀ formula.

Return an explicit non-value result:

- `INCOMPLETE_COVERAGE` with expected/valid counts and per-variable coverage
  when any required coverage threshold fails.
- `INVALID_REQUIRED_INPUTS` with field/reason when an otherwise-covered input
  cannot be used (for example impossible RH, non-finite value, invalid
  geometry, or missing nighttime cloudiness reference).
- `VALID` only when all required inputs and calculations are finite and
  physically usable.

Do not encode failure as `ET0 = 0`. Keep method version, local period, station,
input aggregates, coverage, configuration version, signed result, and exposed
non-negative demand value.

## Worked reference vectors

The tolerances below compare this implementation with published results whose
intermediate values are rounded. Local full-precision formula tests use an
absolute tolerance of `1e-6`.

### Daily FAO-56 Example 17

The official FAO example gives `Tmax=21.5°C`, `Tmin=12.3°C`,
`RHmax=84%`, `RHmin=63%`, `u2=2.078 m/s`, `Rs=22.07 MJ/m²/day`,
`Rn=13.28 MJ/m²/day`, `P=100.1 kPa`, `Delta=0.122 kPa/°C`,
`gamma=0.0666 kPa/°C`, `es=1.997 kPa`, and `ea=1.409 kPa`.
Using the published rounded intermediate values gives:

```text
ET0_day = 3.87711706 mm/day
FAO published result = 3.9 mm/day
acceptance: abs(result - 3.9) <= 0.05 mm/day
```

The weather-radiation subvector in the same example is `Ra=41.09`,
`Rso=30.90`, `Rns=17.00`, `Rnl=3.71`, and `Rn=13.28` MJ/m²/day; test each
result against its published value within `0.02 MJ/m²/day`.

### Hourly FAO-56 Example 19

Use the FAO-published `Rn` and `G` values to independently test Eq. 53:

| Local period | Tmean °C | RH % | u2 m/s | Delta kPa/°C | gamma kPa/°C | Rn MJ/m²/h | G MJ/m²/h | e° kPa | ea kPa | Expected ET₀ mm/h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 02:00–03:00 | 28 | 90 | 1.9 | 0.220 | 0.0673 | -0.100 | -0.050 | 3.780 | 3.402 | 0.00439420 (published 0.00) |
| 14:00–15:00 | 38 | 52 | 3.3 | 0.358 | 0.0673 | 1.749 | 0.175 | 6.625 | 3.445 | 0.62683896 (published 0.63) |

Acceptance against rounded FAO outputs is absolute error at most
`0.01 mm/hour`; the full-precision expected values use `1e-6`.

### Coverage and invalid-input vectors

- Hour: 3,239/3,600 valid in any required input → `INCOMPLETE_COVERAGE`, no
  numeric result; 3,240/3,600 → coverage passes.
- Day: 77,759/86,400 valid in any required input → `INCOMPLETE_COVERAGE`, no
  numeric result; 77,760/86,400 → coverage passes.
- RH outside `[0,100]`, non-finite radiation/wind/temperature, negative wind,
  or non-positive sensor height → `INVALID_REQUIRED_INPUTS`, no numeric result.
- Missing nighttime cloudiness reference → `INVALID_REQUIRED_INPUTS`, not a
  fabricated `ET0 = 0`.
