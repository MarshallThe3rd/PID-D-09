"""Physical validation for caller-selected telemetry measurement fields."""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from numbers import Real
from typing import Any


_NUMERIC_STRING = re.compile(
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z"
)
_TEMPERATURE_FIELDS = frozenset({"air_temp_c", "soil_temp_c"})


@dataclass(frozen=True)
class FieldPolicy:
    """Caller-supplied inclusive hard and normal bounds in canonical units."""

    hard_min: float
    hard_max: float
    normal_min: float
    normal_max: float

    def __post_init__(self) -> None:
        bounds = (self.hard_min, self.hard_max, self.normal_min, self.normal_max)
        if any(isinstance(bound, bool) or not _is_finite_number(bound) for bound in bounds):
            raise ValueError("Field bounds must be finite numbers")
        if not self.hard_min <= self.normal_min <= self.normal_max <= self.hard_max:
            raise ValueError("Normal bounds must be ordered within hard bounds")


@dataclass(frozen=True)
class FieldRepresentation:
    """Explicit alternate representation metadata for a single field."""

    unit: str | None = None
    format: str | None = None


@dataclass(frozen=True)
class FieldIssue:
    field: str
    code: str
    severity: str
    value: Any
    bounds: tuple[float, float] | None = None


@dataclass(frozen=True)
class ValidationResult:
    """Validated values and field-level issues; no message/envelope is implied."""

    values: dict[str, Any]
    issues: tuple[FieldIssue, ...]


def rainfall_field_policy(
    *,
    interval_duration_seconds: float,
    normal_intensity_mm_per_hour: float,
    hard_intensity_mm_per_hour: float,
) -> FieldPolicy:
    """Build rainfall bounds from explicit intensity limits and interval duration."""
    interval = _finite_policy_value("interval_duration_seconds", interval_duration_seconds)
    normal_intensity = _finite_policy_value(
        "normal_intensity_mm_per_hour", normal_intensity_mm_per_hour
    )
    hard_intensity = _finite_policy_value(
        "hard_intensity_mm_per_hour", hard_intensity_mm_per_hour
    )
    if interval <= 0:
        raise ValueError("interval_duration_seconds must be greater than zero")
    if normal_intensity < 0 or hard_intensity < 0:
        raise ValueError("Rainfall intensity limits cannot be negative")
    if normal_intensity > hard_intensity:
        raise ValueError("Normal rainfall intensity cannot exceed the hard limit")

    normal_max = normal_intensity * interval / 3600
    hard_max = hard_intensity * interval / 3600
    return FieldPolicy(0, hard_max, 0, normal_max)


def normalize_timestamp(value: Any, *, format: str) -> datetime:
    """Normalize an explicitly identified timestamp representation to UTC."""
    if format == "iso8601":
        if not isinstance(value, str):
            raise ValueError("timestamp must be an ISO 8601 string")
        iso_value = f"{value[:-1]}+00:00" if value.endswith("Z") else value
        try:
            parsed = datetime.fromisoformat(iso_value)
        except ValueError as error:
            raise ValueError("timestamp must be an ISO 8601 string") from error
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("timestamp must include an explicit UTC offset")
        return parsed.astimezone(timezone.utc)

    if format == "unix_epoch_ms":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Unix epoch milliseconds must be an integer")
        try:
            return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(
                milliseconds=value
            )
        except (OverflowError, ValueError) as error:
            raise ValueError(
                "Unix epoch milliseconds are outside datetime range"
            ) from error

    raise ValueError("format must be 'iso8601' or 'unix_epoch_ms'")


def validate_fields(
    values: Mapping[str, Any],
    field_policies: Mapping[str, FieldPolicy],
    *,
    required_fields: Iterable[str] = (),
    representations: Mapping[str, FieldRepresentation] | None = None,
) -> ValidationResult:
    """Normalize and validate measurement fields independently.

    Required absent fields are reported only when named by the caller. Present
    null values are always reported. Invalid fields are omitted from the returned
    values while all other supplied fields are preserved.
    """
    if not isinstance(values, Mapping):
        raise TypeError("values must be a mapping")
    if not isinstance(field_policies, Mapping):
        raise TypeError("field_policies must be a mapping")
    if any(not isinstance(policy, FieldPolicy) for policy in field_policies.values()):
        raise TypeError("Every field policy must be a FieldPolicy")
    if representations is None:
        representations = {}
    elif not isinstance(representations, Mapping):
        raise TypeError("representations must be a mapping")

    required = _normalize_required_fields(required_fields)
    result_values = dict(values)
    issues: list[FieldIssue] = []
    reported_missing: set[str] = set()

    for field in required:
        if field not in values:
            issues.append(FieldIssue(field, "MISSING_VALUE", "error", None))
            reported_missing.add(field)

    for field, raw_value in values.items():
        if raw_value is None:
            if field not in reported_missing:
                issues.append(FieldIssue(field, "MISSING_VALUE", "error", None))
            result_values.pop(field, None)
            continue

        policy = field_policies.get(field)
        if policy is None:
            continue

        representation = representations.get(field)
        normalized, issue = _normalize_and_validate(field, raw_value, policy, representation)
        if issue is not None:
            issues.append(issue)
            if issue.code != "OUT_OF_NORMAL_RANGE":
                result_values.pop(field, None)
            else:
                result_values[field] = normalized
        else:
            result_values[field] = normalized

    return ValidationResult(result_values, tuple(issues))


def _normalize_and_validate(
    field: str,
    raw_value: Any,
    policy: FieldPolicy,
    representation: FieldRepresentation | None,
) -> tuple[Any, FieldIssue | None]:
    numeric_value = _parse_number(raw_value)
    if numeric_value is None:
        return None, FieldIssue(field, "INVALID_NUMERIC", "error", raw_value)

    unit = representation.unit if isinstance(representation, FieldRepresentation) else None
    value_format = (
        representation.format if isinstance(representation, FieldRepresentation) else None
    )
    if representation is not None and not isinstance(representation, FieldRepresentation):
        return None, FieldIssue(field, "UNSUPPORTED_REPRESENTATION", "error", raw_value)
    if unit is not None and value_format is not None:
        return None, FieldIssue(field, "UNSUPPORTED_REPRESENTATION", "error", raw_value)

    normalized = numeric_value
    if unit is not None:
        if field not in _TEMPERATURE_FIELDS or unit != "F":
            return None, FieldIssue(field, "UNSUPPORTED_REPRESENTATION", "error", raw_value)
        normalized = (numeric_value - 32) * 5 / 9
    elif value_format is not None:
        if field != "moisture_pct" or value_format != "fraction":
            return None, FieldIssue(field, "UNSUPPORTED_REPRESENTATION", "error", raw_value)
        normalized = numeric_value * 100

    if not math.isfinite(normalized):
        return None, FieldIssue(field, "INVALID_NUMERIC", "error", raw_value)
    if not policy.hard_min <= normalized <= policy.hard_max:
        return None, FieldIssue(
            field,
            "OUT_OF_HARD_RANGE",
            "error",
            raw_value,
            (policy.hard_min, policy.hard_max),
        )
    if not policy.normal_min <= normalized <= policy.normal_max:
        return normalized, FieldIssue(
            field,
            "OUT_OF_NORMAL_RANGE",
            "warning",
            raw_value,
            (policy.normal_min, policy.normal_max),
        )
    return normalized, None


def _parse_number(value: Any) -> float | int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        candidate = value.strip()
        if not _NUMERIC_STRING.fullmatch(candidate):
            return None
        try:
            parsed = float(candidate)
        except ValueError:
            return None
    elif isinstance(value, (Real, Decimal)):
        try:
            parsed = float(value)
        except (OverflowError, ValueError):
            return None
    else:
        return None
    return parsed if math.isfinite(parsed) else None


def _normalize_required_fields(required_fields: Iterable[str]) -> tuple[str, ...]:
    if isinstance(required_fields, str):
        raise TypeError("required_fields must be an iterable of field names, not a string")
    try:
        fields = tuple(required_fields)
    except TypeError as error:
        raise TypeError("required_fields must be iterable") from error
    if any(not isinstance(field, str) for field in fields):
        raise TypeError("Required field names must be strings")
    return tuple(dict.fromkeys(fields))


def _finite_policy_value(name: str, value: float) -> float:
    if isinstance(value, bool) or not _is_finite_number(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def _is_finite_number(value: Any) -> bool:
    if not isinstance(value, (Real, Decimal)):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, ValueError):
        return False
