# TICKET-003 — FAO-56 calculation-contract research

**Status: research/proposals only; unapproved. TICKET-003 is not complete.**
This note records evidence from FAO Irrigation and Drainage Paper 56 (FAO-56), plus explicitly labeled project implications. It does not approve an input mapping, coverage rule, tolerance, or implementation. No production calculation code is authorized.

## 1. Primary-source basis and method distinction

FAO-56 identifies the FAO Penman–Monteith method as its standard method for computing reference evapotranspiration from meteorological data. It defines separate daily and hourly equations and input time scales; the hourly result is **mm/hour**, the daily result **mm/day**. The different equations and time-scale inputs mean that a daily final value must be calculated independently, not copied from an accumulated hourly provisional value. [FAO-56, Ch. 4, Eq. 6 and Eq. 53, “ETo calculated with different time steps”](https://www.fao.org/4/X0490E/x0490e08.htm)

The reference surface is hypothetical, well-watered grass. FAO-56 fixes its albedo at 0.23 and the standardized FAO-PM constants embody a 0.12 m reference crop and 70 s/m surface resistance. This is ET₀, not maize ETc; the project’s separate `ETc = Kc × ET₀` rule remains outside this calculation contract. [FAO-56, Ch. 2, “Reference surface” and “FAO Penman-Monteith equation”; Ch. 4, Eq. 6 and Eq. 53](https://www.fao.org/4/X0490E/x0490e06.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)

## 2. Reproducible daily procedure (independent calculation)

### Required values and units

For each complete 24-hour day, the daily FAO-PM equation requires:

| Quantity | Symbol | Unit / source |
|---|---|---|
| Daily maximum and minimum air temperature | `Tmax`, `Tmin` | °C |
| Mean actual vapour pressure for the day | `ea` | kPa; derive from humidity, dewpoint, or psychrometric data |
| Daily mean wind speed at 2 m | `u2` | m/s |
| Net radiation at the reference surface | `Rn` | MJ m⁻² day⁻¹; measured or calculated |
| Site elevation | `z` | m above sea level; used for pressure |
| Latitude and day of year | `φ`, `J` | degrees converted to radians; integer day of year, for `Ra` when needed |

These are the daily inputs and units specified in FAO-56 Chapter 4. For daily periods, FAO says soil heat flux beneath the reference grass is small and may be ignored (`G = 0`, Eq. 42). [FAO-56, Ch. 4, daily time step and Eq. 6; Ch. 3, “Minimum data requirements” and Eq. 42](https://www.fao.org/4/X0490E/x0490e08.htm) · [FAO-56, Ch. 3](https://www.fao.org/4/X0490E/x0490e07.htm)

### Formula and transformations

1. Define the daily mean temperature as `Tmean = (Tmax + Tmin) / 2`; FAO specifies this definition for 24-hour calculations rather than the arithmetic mean of sub-daily temperatures. Compute saturation vapour pressure with
   `e°(T) = 0.6108 exp(17.27 T / (T + 237.3))` kPa (Eq. 11),
   `es = [e°(Tmax) + e°(Tmin)] / 2` kPa (Eq. 12), and
   `Δ = 4098 e°(Tmean) / (Tmean + 237.3)²` kPa °C⁻¹ (Eq. 13). [FAO-56, Ch. 3, Eqs. 9, 11–13](https://www.fao.org/4/X0490E/x0490e07.htm)

2. Derive `ea` using one declared method:
   - With daily maximum/minimum RH:
     `ea = [e°(Tmin) RHmax/100 + e°(Tmax) RHmin/100] / 2` kPa (Eq. 17).
   - With dewpoint: `ea = e°(Tdew)` (Eq. 14).
   - If only `RHmean` is available: `ea = es RHmean/100` (Eq. 19). FAO calls this less desirable than Eqs. 17–18 because of nonlinearities; FAO defines `RHmean` here as the average of daily `RHmax` and `RHmin`, not necessarily a time-weighted average of high-frequency readings. [FAO-56, Ch. 3, Eqs. 14, 17–19 and Box 7](https://www.fao.org/4/X0490E/x0490e07.htm)

3. If wind is not already measured at 2 m, convert a measurement `uz` at height `z_wind` metres with
   `u2 = uz × 4.87 / ln(67.8 z_wind − 5.42)` (Eq. 47). Convert any km/h wind value to m/s first (`÷ 3.6`). FAO-56 also advises limiting daily `u2` to at least about 0.5 m/s in the ET₀ equation under very calm conditions. [FAO-56, Ch. 3, Eq. 47 and “Wind speed”](https://www.fao.org/4/X0490E/x0490e07.htm)

4. If `Rn` is not measured, compute it using `Rn = Rns − Rnl` (Eq. 40). For the reference grass, `Rns = 0.77 Rs` (Eq. 38). With no calibrated clear-sky coefficients, `Rso = (0.75 + 2×10⁻⁵ z) Ra` (Eq. 37); compute daily `Ra` and daylight duration `N` from latitude and day of year (Eqs. 21–27 and 34). Then calculate
   `Rnl = 4.903×10⁻⁹ × [(Tmax,K⁴ + Tmin,K⁴)/2] × (0.34 − 0.14√ea) × (1.35 Rs/Rso − 0.35)` (Eq. 39),
   with `Tmax,K = Tmax + 273.16`, `Tmin,K = Tmin + 273.16`, and cap `Rs/Rso` at 1.0. If measured sunshine duration `n` is used instead of measured solar energy, `Rs = (0.25 + 0.50 n/N) Ra` (Eq. 35) is the default when local Angström coefficients are unavailable. [FAO-56, Ch. 3, Eqs. 21–27, 34–40 and Box 10](https://www.fao.org/4/X0490E/x0490e07.htm)

5. From elevation, calculate atmospheric pressure
   `P = 101.3 [(293 − 0.0065 z)/293]⁵·²⁶` kPa (Eq. 7), then `γ = 0.000665 P` kPa °C⁻¹ (Eq. 8; equivalent to the constants defined there). Substitute into daily FAO-PM (Eq. 6):
   `ET0 = [0.408 Δ (Rn − G) + γ [900/(Tmean + 273)] u2 (es − ea)] / [Δ + γ (1 + 0.34 u2)]` mm/day, with `G = 0` for this daily procedure. The 0.408 factor converts radiation energy to equivalent water depth. [FAO-56, Ch. 3, Eqs. 7–8 and 20; Ch. 4, Eq. 6 and Eq. 42](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)

### Project-data implications (not FAO requirements)

- The project specifies `air_temp_c`, `humidity_pct`, `wind_ms`, and `solar_wm2`; wind height is 2 m, and the site elevation is 500 m. Thus no wind-height correction is required unless the approved sensor metadata changes. Substituting 500 m into FAO Eqs. 7–8 gives `P ≈ 95.52765 kPa`, `γ ≈ 0.0635259 kPa °C⁻¹` (independently evaluated here). [Project SPEC §§4.2, 5.3](../../SPEC.md) · [FAO-56, Ch. 3, Eqs. 7–8 and 47](https://www.fao.org/4/X0490E/x0490e07.htm)
- `solar_wm2` is an incoming-radiation intensity, not daily `Rs` energy or `Rn`. If each value is an interval-mean flux, convert and integrate it as
  `Rs_interval [MJ m⁻²] = solar_wm2 [W m⁻²] × interval_duration_seconds [s] / 1,000,000`,
  then sum valid interval energies over the day. FAO gives the compatible unit conversion (`1 W m⁻² = 0.0864 MJ m⁻² day⁻¹`; equivalently `0.0036 MJ m⁻²` per hour at constant 1 W m⁻²) and radiation units; the interval-mean interpretation and integration of the project’s one-second records are **project assumptions**, not an FAO-prescribed sampling rule. If the readings are instantaneous rather than interval means, a reconstruction/interpolation method must first be decided. [FAO-56, Ch. 3, Table 3 and Eqs. 20, 38–40](https://www.fao.org/4/X0490E/x0490e07.htm) · [Project SPEC §§5.2–5.3, 10.1](../../SPEC.md)
- The SPEC calls for “daily mean relative humidity.” That alone does not select an FAO humidity method. An unapproved candidate mapping is to derive daily `RHmax` and `RHmin` from quality-qualified sub-daily values and use Eq. 17; alternatively use Eq. 19 only if the project explicitly defines the value as FAO’s `RHmean`. Directly averaging the one-second samples and treating that as Eq. 19’s `RHmean` is not specified by FAO-56. [FAO-56, Ch. 3, Eqs. 17–19](https://www.fao.org/4/X0490E/x0490e07.htm) · [Project SPEC §§10.1, 18, decision 3](../../SPEC.md)

## 3. Reproducible hourly procedure (independent calculation)

### Required values and units

For each hourly period, FAO-56 Eq. 53 requires mean hourly air temperature `Thr` (°C), average hourly RH `RHhr` (%), average hourly 2 m wind `u2` (m/s), net radiation `Rn` (MJ m⁻² hour⁻¹), and soil heat flux `G` (MJ m⁻² hour⁻¹). If `Rn` is derived rather than measured, hourly extraterrestrial radiation additionally needs latitude, day of year, standard-clock interval boundaries, the time-zone central longitude `Lz`, site longitude `Lm`, and seasonal solar-time correction. Elevation supplies `P` and `γ`. [FAO-56, Ch. 4, Eqs. 53–54 and “Hourly time step”; Ch. 3, Eqs. 7–8 and 28–33](https://www.fao.org/4/X0490E/x0490e08.htm) · [FAO-56, Ch. 3](https://www.fao.org/4/X0490E/x0490e07.htm)

### Formula and transformations

1. For the hour, compute `Tmean = Thr`, `e°(Thr)` and `Δ` from Eqs. 11 and 13, and
   `ea = e°(Thr) × RHhr/100` kPa (Eq. 54). The hourly formula uses hourly mean RH and temperature; do not reuse the daily Eq. 17/19 transformation. [FAO-56, Ch. 3, Eqs. 11 and 13; Ch. 4, Eqs. 53–54](https://www.fao.org/4/X0490E/x0490e08.htm)

2. If the solar sensor gives interval-mean `W m⁻²`, integrate its valid sub-intervals to `Rs` in `MJ m⁻² hour⁻¹` with the same dimensional conversion as above. This is only valid under the interval-mean assumption; FAO-56 specifies total hourly solar radiation as `MJ m⁻² hour⁻¹`, but does not define how to resample one-second telemetry. [FAO-56, Ch. 3, Table 3; Ch. 4, hourly inputs and Eq. 53](https://www.fao.org/4/X0490E/x0490e08.htm)

3. When hourly `Rn` must be derived:
   - Convert latitude to radians, compute `dr = 1 + 0.033 cos(2πJ/365)` (Eq. 23), `δ = 0.409 sin(2πJ/365 − 1.39)` (Eq. 24), and `b = 2π(J−81)/364`. Compute
     `Sc = 0.1645 sin(2b) − 0.1255 cos(b) − 0.025 sin(b)` hours (Eqs. 32–33).
   - Express both longitudes in FAO’s degrees-west convention. For midpoint standard-clock time `t` hours,
     `w = (π/12)[t + 0.06667(Lz − Lm) + Sc − 12]`; derive start/end angles `w1`, `w2` the same way using their standard-clock times (Eqs. 29–31). The site longitude correction is part of the solar-time conversion, not a substitute for the time-zone central longitude.
   - Compute hourly extraterrestrial radiation (Eq. 28):
     `Ra = (12×60/π) × 0.0820 × dr × [(w2−w1) sinφ sinδ + cosφ cosδ (sin w2 − sin w1)]` MJ m⁻² hour⁻¹. If the sun is below the horizon, `Ra = 0`. With uncalibrated coefficients, `Rso = (0.75 + 2×10⁻⁵z) Ra` and `Rns = 0.77Rs` (Eqs. 37–38).
   - Calculate hourly `Rnl` from Eq. 39 with `σ = (4.903×10⁻⁹)/24 = 2.043×10⁻¹⁰ MJ m⁻² K⁻⁴ hour⁻¹`, hourly `TK = Thr + 273.16`, `ea`, and `Rs/Rso` capped at 1; then `Rn = Rns − Rnl` (Eq. 40). At night, `Rs/Rso` is undefined from zero `Rs` and `Rso`; FAO recommends carrying forward the ratio from a period 2–3 hours before sunset, or gives approximate climate-class alternatives (`0.4–0.6` humid/subhumid; `0.7–0.8` arid/semiarid; `0.3` total cloud cover). [FAO-56, Ch. 3, Eqs. 22–24 and 28–40; Ch. 4, hourly radiation discussion after Eq. 54](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)

4. Hourly soil heat flux is not zero by default: FAO gives `G = 0.1 Rn` in daylight (Eq. 45) and `G = 0.5 Rn` at night (Eq. 46), in MJ m⁻² hour⁻¹. [FAO-56, Ch. 3, Eqs. 45–46](https://www.fao.org/4/X0490E/x0490e07.htm)

5. Compute `P` and `γ` from Eqs. 7–8, and calculate
   `ET0 = [0.408 Δ (Rn − G) + γ [37/(Thr + 273)] u2 (e°(Thr) − ea)] / [Δ + γ (1 + 0.34 u2)]` mm/hour (Eq. 53). The hourly `37` coefficient and hourly `Rn`, `G` must not be replaced by the daily `900` coefficient or daily radiation values. [FAO-56, Ch. 4, Eq. 53](https://www.fao.org/4/X0490E/x0490e08.htm)

### Longitude, timezone, and hour boundaries

FAO-56 defines `t` as standard clock time, `Lz` as the longitude of the local time-zone centre in degrees west of Greenwich, `Lm` as site longitude in degrees west, and `Sc` as seasonal correction; its examples use longitude explicitly in solar-time calculation. For example, FAO’s Senegal hourly example uses `Lz = 15°W`, `Lm = 16.25°W`, and `Sc = 0.1889 h`. [FAO-56, Ch. 3, Eqs. 29–33 and Example 19 in Ch. 4](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4, Example 19](https://www.fao.org/4/X0490E/x0490e08.htm)

For the project, event timestamps are UTC and calendar reporting uses `Asia/Jakarta`; the site latitude and elevation are specified, but the weather-station longitude is not. A candidate configuration would convert UTC to Asia/Jakarta standard-clock time for local hour grouping, set the UTC+7 zone-centre meridian to 105°E (equivalently 255° in FAO’s degrees-west convention), and require an explicit station longitude `Lm` in the same convention. These are project configuration/mapping choices; FAO-56 does not prescribe an IANA timezone, UTC conversion, civil-day boundary, daylight-saving policy, or how the project should choose a representative longitude. Without station longitude, the hourly `Ra` calculation is not fully configured. [Project SPEC §§4.2, 5.1, 10.2, 18 decision 3](../../SPEC.md) · [FAO-56, Ch. 3, Eqs. 29–33](https://www.fao.org/4/X0490E/x0490e07.htm)

## 4. Hand-checkable reference vectors and independent calculations

The two vectors below reproduce FAO-56’s own worked examples, then independently evaluate the printed equations using unrounded arithmetic. Intermediate values are shown so the calculations can be checked without implementing a full pipeline. These values are **candidate test vectors**, not approved project tests.

### Daily vector — FAO-56 Example 18, Uccle, 6 July

**Inputs:** `Tmax=21.5°C`, `Tmin=12.3°C`, `RHmax=84%`, `RHmin=63%`, wind `10 km/h` at 10 m, sunshine `n=9.25 h`, latitude `50.80°N`, elevation `z=100 m`, `J=187`. FAO identifies these as Example 18 inputs. [FAO-56, Ch. 4, Example 18](https://www.fao.org/4/X0490E/x0490e08.htm)

**Independent calculation (FAO Eqs. 6–13, 17, 21–25, 34–40, 42, 47):**

| Intermediate | Calculation | Result |
|---|---|---:|
| `Tmean` | `(21.5+12.3)/2` | `16.9000°C` |
| `P`, `γ` | Eqs. 7–8 at 100 m | `100.1235 kPa`, `0.0665821 kPa/°C` |
| `u2` | `(10/3.6)×4.87/ln(67.8×10−5.42)` | `2.07764 m/s` |
| `Δ` | Eq. 13 at 16.9°C | `0.122113 kPa/°C` |
| `es`, `ea` | Eqs. 11–12, 17 | `1.99749 kPa`, `1.40862 kPa` |
| `Ra`, `N` | Eqs. 21–25, 34 | `41.0884 MJ/m²/day`, `16.1046 h` |
| `Rs` | `(0.25+0.50×9.25/16.1046)Ra` | `22.0721 MJ/m²/day` |
| `Rso`, `Rns`, `Rnl` | Eqs. 37–39; `Rs/Rso` capped at 1 | `30.8985`, `16.9955`, `3.71229 MJ/m²/day` |
| `Rn`, `G` | Eqs. 40, 42 | `13.2832`, `0 MJ/m²/day` |
| **ET₀** | Eq. 6 | **`3.88026 mm/day`** |

FAO reports `ET₀ = 3.88`, rounded to `3.9 mm/day`. Its tabular intermediate rounding is coarser than the independent arithmetic above. A candidate comparison tolerance is **±0.02 mm/day** around `3.8803`: it allows published/manual rounding while remaining well below a 0.1 mm/day change. This is a numerical reproduction tolerance, not a claim about agronomic accuracy and not yet approved. [FAO-56, Ch. 4, Example 18](https://www.fao.org/4/X0490E/x0490e08.htm)

### Hourly vector — FAO-56 Example 19, N’Diaye, 1 October

FAO Example 19 supplies both a night and a daylight hour. The `14:00–15:00` vector is the primary positive-radiation check; the `02:00–03:00` vector checks the nighttime cloud-ratio and soil-heat-flux branch. [FAO-56, Ch. 4, Example 19](https://www.fao.org/4/X0490E/x0490e08.htm)

**Daylight inputs:** `Thr=38°C`, `RHhr=52%`, `u2=3.3 m/s`, measured hourly `Rs=2.450 MJ/m²/hour`, `z=8 m`, latitude `16.22°N`, `J=274`; standard-clock period 14:00–15:00, `Lz=15°W`, `Lm=16.25°W`.

**Independent calculation (FAO Eqs. 7–8, 11, 13, 23–24, 28–33, 37–40, 45, 53–54):**

| Intermediate | Calculation | Result |
|---|---|---:|
| `Sc` | Eq. 32, `b=2π(274−81)/364` | `0.188942 h` |
| `w1`, `w2` | Eqs. 29–31 with longitude correction | `0.551246`, `0.813045 rad` |
| `Ra` | Eq. 28 for this hour | `3.54334 MJ/m²/hour` |
| `P`, `γ` | Eqs. 7–8 at 8 m | `101.2055 kPa`, `0.0673016 kPa/°C` |
| `Δ`, `e°`, `ea` | Eqs. 11, 13, 54 | `0.358203 kPa/°C`, `6.62476 kPa`, `3.44487 kPa` |
| `Rso`, `Rns`, `Rnl` | Eqs. 37–39; `Rs/Rso=0.92172` | `2.65806828`, `1.88650000`, `0.137286602 MJ/m²/hour` |
| `Rn`, `G` | Eqs. 40, 45 | `1.74921340`, `0.174921340 MJ/m²/hour` |
| **ET₀** | Eq. 53 | **`0.626923979 mm/hour`** |

FAO reports `0.63 mm/hour`. The independent unrounded result is
`0.626923979 mm/hour`; for six-decimal display it is `0.626924 mm/hour`.
This is distinct from the FAO source's one/two-decimal presentation.
A candidate tolerance of **±0.01 mm/hour** is consistent with the source’s
two-decimal hourly output and rounded intermediates. [FAO-56, Ch. 4, Example 19](https://www.fao.org/4/X0490E/x0490e08.htm)

**Night inputs:** `Thr=28°C`, `RHhr=90%`, `u2=1.9 m/s`, `z=8 m`, and nighttime cloudiness ratio `Rs/Rso=0.8` (the FAO example’s assumed ratio); `Ra=Rs=Rso=0` for the nighttime hour.

The independent calculation gives `e°=3.77993036 kPa`, `ea=3.40193733 kPa`, `Δ=0.220080342 kPa/°C`, `Rnl=0.100328274`, `Rn=−0.100328274`, `G=0.5Rn=−0.050164137 MJ/m²/hour`, and **unrounded ET₀=`0.004343702 mm/hour`**. It is displayed as `0.004344 mm/hour` at six decimal places or `0.00 mm/hour` by FAO's source rounding. Use the same candidate **±0.01 mm/hour** tolerance, and compare the unrounded value before display rounding. Do not silently clamp negative equation results unless a separate, approved rule specifies that behavior. [FAO-56, Ch. 3, Eqs. 39–40, 46; Ch. 4, Eqs. 53–54 and Example 19](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)

## 5. Missing-input and coverage policy: FAO rule vs project proposal

### What FAO-56 says

- Daily FAO-PM needs daily maximum/minimum air temperature, actual vapour pressure, 2 m wind, and net radiation. When variables are missing, FAO-56 **strongly recommends estimating missing climate data with its Chapter 3 procedures and retaining FAO-PM**, rather than switching to an alternative ET₀ formula. It says there is no dependable way to estimate missing air temperature and identifies daily `Tmax`/`Tmin` as minimum data requirements. [FAO-56, Ch. 3, “Estimating missing climatic data” and “Minimum data requirements”; Ch. 4, “Calculation procedures with missing data”](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)
- Examples of FAO missing-data methods are: estimate `ea` from `Tdew ≈ Tmin` where locally suitable (Eq. 48, with extra caution/calibration in arid regions); estimate daily `Rs` from temperature range using `Rs = kRs √(Tmax−Tmin) Ra`, with empirical `kRs≈0.16` for interior and `≈0.19` for coastal locations (Eq. 50); use suitable nearby stations subject to the stated climate/terrain checks; or temporarily estimate missing wind as `u2=2 m/s` (Chapter 3, missing humidity/radiation/wind sections and Example 20). FAO cautions that estimated radiation may be unsuitable as a “true” single-day estimate and should often be used in multi-day averages. These are estimation methods, not evidence that a sensor gap is zero. [FAO-56, Ch. 3, Eqs. 48–50 and “Missing wind speed data”; Ch. 4, Example 20](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)
- These Chapter 3 missing-data procedures are principally described for daily, ten-day, or monthly climate inputs. FAO-56 does not define a universal one-second or partial-hour coverage threshold or a generic rule to interpolate missing sensor intervals into hourly measurements. [FAO-56, Ch. 3, “Estimating missing climatic data”; Ch. 4, hourly input requirements](https://www.fao.org/4/X0490E/x0490e07.htm) · [FAO-56, Ch. 4](https://www.fao.org/4/X0490E/x0490e08.htm)

### Project policy already stated vs still a proposal

The SPEC sets a **90% valid-interval coverage threshold independently for each required input**: 3,240/3,600 intervals for an hour and 77,760/86,400 for a day at one-second cadence. It requires incomplete periods to have an explicit status and no published numeric ET₀; missing weather is not zero-filled. These are project policies, **not FAO-56 thresholds**. [Project SPEC §§5.2, 10.1–10.3, 18 decision 3](../../SPEC.md)

Whether to estimate a missing *climate variable* using FAO’s Chapter 3 guidance, versus reject a period for insufficient *sensor-interval coverage*, is a separate choice. FAO’s recommendation to estimate missing climate variables does not approve the project’s 90% rule, specify how to compute its denominator, or define the status/reason for a rejected hour/day. Conversely, meeting a project coverage threshold does not by itself establish that a daily mean/maximum/minimum or radiation total is representative. The project must decide how valid intervals form each statistic and whether any estimated value is allowed; preserve the distinction between observed, derived, estimated, and unavailable inputs. [FAO-56, Ch. 3, missing-data sections; Project SPEC §§5.2, 10.1–10.3](https://www.fao.org/4/X0490E/x0490e07.htm) · [Project SPEC](../../SPEC.md)

## 6. FAO-56 does not prescribe these project choices

The following are not resolved by FAO-56 and must remain explicit project decisions rather than being presented as FAO rules:

1. **Sampling/aggregation:** what the project’s one-second `solar_wm2` observation represents (instantaneous vs interval mean), interval-boundary inclusivity, missing sub-interval handling, integration/interpolation, and minimum count/coverage. FAO defines meteorological interval inputs and their units, not the project’s telemetry resampling contract.
2. **Daily humidity mapping:** how project humidity samples produce FAO `RHmax`, `RHmin`, `RHmean`, or `ea`; in particular, the SPEC’s daily mean RH field is not enough to silently select Eq. 17 or to reinterpret Eq. 19’s defined `RHmean`.
3. **Solar-time configuration:** a Malang/weather-station longitude, how to select the time-zone centre, conversion from UTC to the project’s `Asia/Jakarta` standard-clock intervals, local-hour/day boundary policy, and DST/repeated-hour behavior. FAO supplies the solar equations and longitude definitions, not an IANA-timezone procedure; the station longitude is absent from the SPEC.
4. **Coverage and statuses:** the SPEC’s 90% thresholds, the per-variable denominator/coverage calculation, whether estimation is permitted, and status/reason strings such as `INCOMPLETE_COVERAGE` or `INVALID_REQUIRED_INPUTS`.
5. **Calculation precision:** output/display rounding and acceptance tolerances. The tolerances suggested above are candidate reproducibility thresholds grounded in FAO example precision, not an FAO-prescribed tolerance or team approval.
6. **Project scope:** the cadence and zone mapping, ET₀ provisional/final lifecycle, whether hourly outputs are accumulated from local midnight, and how ETc/Kc and water-balance logic consume ET₀.

FAO-56 does say that hourly ET₀ values summed over 24 hours tend to compensate hourly differences and are generally equivalent to a 24-hour calculation; it does not make an hourly sum the daily calculation itself. The project’s independent daily final calculation is consistent with the distinction between Eq. 53 and Eq. 6. [FAO-56, Ch. 4, “Hourly time step”; Project SPEC §10.3](https://www.fao.org/4/X0490E/x0490e08.htm) · [Project SPEC](../../SPEC.md)

## 7. Decisions still needed before completion

The FAO equations and source-example vectors are now documented, but TICKET-003 remains open. Before implementation, the team still needs to approve: (1) hourly station longitude and solar-time configuration; (2) solar telemetry interval semantics and integration; (3) daily RH-to-`ea` mapping, likely including daily `RHmax`/`RHmin` or an explicitly defined `RHmean`; (4) daily/hourly input aggregation and estimation versus incomplete-coverage behavior; and (5) both vector tolerances. This note does not edit the SPEC, change ticket status, approve those proposals, or complete TICKET-003. [Project SPEC §§10.1–10.3, 18 decision 3](../../SPEC.md) · [TICKET-003 acceptance criteria and Definition of Done](../TICKET-003.md)

## 8. Independent numerical verification record

The candidate Example 18 and Example 19 values were independently transcribed
and evaluated with unrounded double-precision arithmetic. The daylight
longitude vector used FAO's degrees-west convention: `Lz=15` and `Lm=16.25`.
The independent run reproduced:

| Vector | Independent result | FAO printed result |
|---|---:|---:|
| Daily Example 18 | 3.88025945 mm/day | 3.88 mm/day |
| Hourly Example 19 daylight | 0.626923979 mm/hour | 0.63 mm/hour |
| Hourly Example 19 night | 0.004343702 mm/hour | 0.00 mm/hour |

The exact 90% boundaries were also independently checked:

- hourly `3240/3600 = 90%` qualifies; `3239/3600 = 89.9722%` fails;
- daily `77760/86400 = 90%` qualifies; `77759/86400 = 89.9988426%` fails.

This verification confirms equation transcription and threshold arithmetic.
It does not change the open mapping decisions or approve the candidate vectors
and tolerances. The project status contract and no-fallback boundary vectors are
recorded in [docs/et0-method.md](../../docs/et0-method.md).

## FAO-56 primary sources

- [FAO Irrigation and Drainage Paper 56, Chapter 3 — Meteorological data](https://www.fao.org/4/X0490E/x0490e07.htm), including Eqs. 7–8, 11–20, 21–50, radiation Table 3, hourly solar-time definitions, missing-data guidance, and Example 2.
- [FAO Irrigation and Drainage Paper 56, Chapter 4 — Determination of ETo](https://www.fao.org/4/X0490E/x0490e08.htm), including daily Eq. 6, hourly Eq. 53–54, daily Example 18, hourly Example 19, and missing-data guidance.
- [FAO Irrigation and Drainage Paper 56, Chapter 2 — FAO Penman–Monteith equation](https://www.fao.org/4/X0490E/x0490e06.htm), for the reference surface and standardized method.

All external agronomic/method evidence cited in this note is from FAO-56’s FAO-hosted primary text. No secondary source was used.
