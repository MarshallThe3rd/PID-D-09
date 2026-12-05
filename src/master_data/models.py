"""Immutable configuration values drawn only from approved SPEC defaults."""

from dataclasses import dataclass
from datetime import date
import math
from numbers import Real


class ConfigurationValidationError(ValueError):
    """Raised when a master-data value or relationship is invalid."""


def _require_finite(name: str, value: Real) -> None:
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
    ):
        raise ConfigurationValidationError(f"{name} must be a finite number")


def _require_nonblank(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationValidationError(f"{name} must be a non-empty string")


@dataclass(frozen=True, slots=True)
class SiteDefaults:
    location: str
    latitude_deg: float
    elevation_m: float
    wind_measurement_height_m: float
    block_area_m2: float

    def __post_init__(self) -> None:
        _require_nonblank("location", self.location)
        for name in (
            "latitude_deg",
            "elevation_m",
            "wind_measurement_height_m",
            "block_area_m2",
        ):
            _require_finite(name, getattr(self, name))
        if self.block_area_m2 <= 0:
            raise ConfigurationValidationError("block_area_m2 must be positive")


@dataclass(frozen=True, slots=True)
class CropStage:
    name: str
    first_day: int
    last_day: int
    kc_start: float
    kc_end: float
    root_depth_start_m: float
    root_depth_end_m: float

    def __post_init__(self) -> None:
        _require_nonblank("stage name", self.name)
        if (
            isinstance(self.first_day, bool)
            or isinstance(self.last_day, bool)
            or not isinstance(self.first_day, int)
            or not isinstance(self.last_day, int)
            or self.first_day > self.last_day
        ):
            raise ConfigurationValidationError("crop stage day range is invalid")
        for name in (
            "kc_start",
            "kc_end",
            "root_depth_start_m",
            "root_depth_end_m",
        ):
            _require_finite(name, getattr(self, name))


@dataclass(frozen=True, slots=True)
class CropDefaults:
    crop_name: str
    planting_date: date
    planting_timezone: str
    active_first_day: int
    active_last_day: int
    stages: tuple[CropStage, ...]

    def __post_init__(self) -> None:
        _require_nonblank("crop_name", self.crop_name)
        _require_nonblank("planting_timezone", self.planting_timezone)
        if not isinstance(self.planting_date, date):
            raise ConfigurationValidationError("planting_date must be a date")
        if (
            isinstance(self.active_first_day, bool)
            or isinstance(self.active_last_day, bool)
            or not isinstance(self.active_first_day, int)
            or not isinstance(self.active_last_day, int)
            or self.active_first_day > self.active_last_day
        ):
            raise ConfigurationValidationError("crop active-day range is invalid")
        if not self.stages:
            raise ConfigurationValidationError("at least one crop stage is required")

        expected_first_day = self.active_first_day
        for stage in self.stages:
            if stage.first_day != expected_first_day:
                raise ConfigurationValidationError(
                    "crop stages must be ordered, contiguous, and non-overlapping"
                )
            expected_first_day = stage.last_day + 1
        if self.stages[-1].last_day != self.active_last_day:
            raise ConfigurationValidationError(
                "crop stages must cover the complete active-day range"
            )


@dataclass(frozen=True, slots=True)
class SoilDefaults:
    target_vwc_pct: float
    field_capacity_vwc_pct: float
    wilting_point_vwc_pct: float
    rainfall_infiltration_factor: float
    alpha: float
    initial_vwc_pct: float
    initial_deficit_mm: float
    initial_surplus_mm: float
    initial_drainage_mm: float

    def __post_init__(self) -> None:
        for name in (
            "target_vwc_pct",
            "field_capacity_vwc_pct",
            "wilting_point_vwc_pct",
            "rainfall_infiltration_factor",
            "alpha",
            "initial_vwc_pct",
            "initial_deficit_mm",
            "initial_surplus_mm",
            "initial_drainage_mm",
        ):
            _require_finite(name, getattr(self, name))
        if not (
            self.wilting_point_vwc_pct
            < self.target_vwc_pct
            < self.field_capacity_vwc_pct
        ):
            raise ConfigurationValidationError(
                "wilting point must be below target VWC, which must be "
                "below field capacity"
            )
        if not 0 <= self.alpha <= 1:
            raise ConfigurationValidationError("alpha must be between 0 and 1")


@dataclass(frozen=True, slots=True)
class ValveDefaults:
    nominal_flow_lpm: float
    normal_variation_fraction: float
    hard_capacity_lpm: float

    def __post_init__(self) -> None:
        for name in (
            "nominal_flow_lpm",
            "normal_variation_fraction",
            "hard_capacity_lpm",
        ):
            _require_finite(name, getattr(self, name))


@dataclass(frozen=True, slots=True)
class RainfallBounds:
    interval_duration_s: float
    normal_max_mm_per_interval: float
    hard_max_mm_per_interval: float


@dataclass(frozen=True, slots=True)
class RainfallDefaults:
    max_intensity_mm_per_hour: float
    default_interval_duration_s: float
    detection_threshold_mm: float
    post_rain_holdoff_s: float

    def __post_init__(self) -> None:
        for name in (
            "max_intensity_mm_per_hour",
            "default_interval_duration_s",
            "detection_threshold_mm",
            "post_rain_holdoff_s",
        ):
            _require_finite(name, getattr(self, name))
        if self.max_intensity_mm_per_hour <= 0:
            raise ConfigurationValidationError(
                "max_intensity_mm_per_hour must be positive"
            )
        if self.default_interval_duration_s <= 0:
            raise ConfigurationValidationError(
                "default_interval_duration_s must be positive"
            )
        if self.detection_threshold_mm < 0 or self.post_rain_holdoff_s < 0:
            raise ConfigurationValidationError(
                "rain threshold and holdoff must not be negative"
            )

    def bounds_for_interval(
        self, interval_duration_s: float | None = None
    ) -> RainfallBounds:
        duration = (
            self.default_interval_duration_s
            if interval_duration_s is None
            else interval_duration_s
        )
        _require_finite("interval_duration_s", duration)
        if duration <= 0:
            raise ConfigurationValidationError("interval_duration_s must be positive")
        maximum = self.max_intensity_mm_per_hour * duration / 3600
        # The SPEC says the current normal and hard rainfall maxima coincide.
        return RainfallBounds(duration, maximum, maximum)


@dataclass(frozen=True, slots=True)
class AlertThresholds:
    soil_moisture_low_pct: float
    soil_moisture_high_pct: float
    soil_temperature_low_c: float
    soil_temperature_high_c: float

    def __post_init__(self) -> None:
        for name in (
            "soil_moisture_low_pct",
            "soil_moisture_high_pct",
            "soil_temperature_low_c",
            "soil_temperature_high_c",
        ):
            _require_finite(name, getattr(self, name))
        if self.soil_moisture_low_pct >= self.soil_moisture_high_pct:
            raise ConfigurationValidationError(
                "soil moisture low threshold must be below its high threshold"
            )
        if self.soil_temperature_low_c >= self.soil_temperature_high_c:
            raise ConfigurationValidationError(
                "soil temperature low threshold must be below its high threshold"
            )


@dataclass(frozen=True, slots=True)
class RecommendationDefaults:
    irrigation_deficit_threshold_mm: float

    def __post_init__(self) -> None:
        _require_finite(
            "irrigation_deficit_threshold_mm",
            self.irrigation_deficit_threshold_mm,
        )


@dataclass(frozen=True, slots=True)
class MasterDefaults:
    site: SiteDefaults
    crop: CropDefaults
    soil: SoilDefaults
    valve: ValveDefaults
    rainfall: RainfallDefaults
    alerts: AlertThresholds
    recommendation: RecommendationDefaults


def approved_defaults() -> MasterDefaults:
    """Return the SPEC's explicit defaults without assigning IDs or effective dates."""
    return MasterDefaults(
        site=SiteDefaults(
            location="Malang, East Java, Indonesia",
            latitude_deg=-7.9666,
            elevation_m=500.0,
            wind_measurement_height_m=2.0,
            block_area_m2=10.0,
        ),
        crop=CropDefaults(
            crop_name="maize",
            planting_date=date(2026, 11, 1),
            planting_timezone="Asia/Jakarta",
            active_first_day=0,
            active_last_day=119,
            stages=(
                CropStage("Initial", 0, 20, 0.30, 0.30, 0.20, 0.20),
                CropStage("Development", 21, 55, 0.30, 1.20, 0.20, 0.80),
                CropStage("Mid-season", 56, 95, 1.20, 1.20, 0.80, 1.00),
                CropStage("Late-season", 96, 119, 1.20, 0.60, 1.00, 1.00),
            ),
        ),
        soil=SoilDefaults(
            target_vwc_pct=30.0,
            field_capacity_vwc_pct=35.0,
            wilting_point_vwc_pct=15.0,
            rainfall_infiltration_factor=0.80,
            alpha=0.30,
            initial_vwc_pct=30.0,
            initial_deficit_mm=0.0,
            initial_surplus_mm=0.0,
            initial_drainage_mm=0.0,
        ),
        valve=ValveDefaults(
            nominal_flow_lpm=10.0,
            normal_variation_fraction=0.10,
            hard_capacity_lpm=100.0,
        ),
        rainfall=RainfallDefaults(
            max_intensity_mm_per_hour=300.0,
            default_interval_duration_s=1.0,
            detection_threshold_mm=0.0,
            post_rain_holdoff_s=30 * 60,
        ),
        alerts=AlertThresholds(
            soil_moisture_low_pct=15.0,
            soil_moisture_high_pct=45.0,
            soil_temperature_low_c=18.0,
            soil_temperature_high_c=40.0,
        ),
        recommendation=RecommendationDefaults(
            irrigation_deficit_threshold_mm=20.0
        ),
    )
