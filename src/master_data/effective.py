"""Effective-time configuration lookup with explicit half-open boundaries."""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType
from typing import Generic, TypeVar
from zoneinfo import ZoneInfo

from .models import ConfigurationValidationError

T = TypeVar("T")
JAKARTA = ZoneInfo("Asia/Jakarta")


def _identifier(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationValidationError(
            f"{name} must be a non-empty opaque identifier"
        )


def _jakarta_time(name: str, value: datetime) -> datetime:
    if (
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise ConfigurationValidationError(f"{name} must be timezone-aware")
    return value.astimezone(JAKARTA)


@dataclass(frozen=True, slots=True)
class EffectiveVersion(Generic[T]):
    target_id: str
    version_id: str
    effective_start: datetime
    effective_end: datetime | None
    value: T

    def __post_init__(self) -> None:
        _identifier("target_id", self.target_id)
        _identifier("version_id", self.version_id)
        start = _jakarta_time("effective_start", self.effective_start)
        end = (
            None
            if self.effective_end is None
            else _jakarta_time("effective_end", self.effective_end)
        )
        if end is not None and start >= end:
            raise ConfigurationValidationError(
                "effective_start must be earlier than effective_end"
            )
        object.__setattr__(self, "effective_start", start)
        object.__setattr__(self, "effective_end", end)


class EffectiveConfigurationRegistry(Generic[T]):
    """Read-only registry; intervals are [effective_start, effective_end)."""

    def __init__(self, versions: Iterable[EffectiveVersion[T]]) -> None:
        by_target: dict[str, list[EffectiveVersion[T]]] = defaultdict(list)
        seen_version_ids: set[str] = set()
        for version in versions:
            if version.version_id in seen_version_ids:
                raise ConfigurationValidationError(
                    f"duplicate version identifier {version.version_id!r}"
                )
            seen_version_ids.add(version.version_id)
            by_target[version.target_id].append(version)

        frozen_groups: dict[str, tuple[EffectiveVersion[T], ...]] = {}
        for target_id, target_versions in by_target.items():
            ordered = tuple(
                sorted(target_versions, key=lambda version: version.effective_start)
            )
            for previous, current in zip(ordered, ordered[1:]):
                if (
                    previous.effective_end is None
                    or current.effective_start < previous.effective_end
                ):
                    raise ConfigurationValidationError(
                        f"overlapping effective ranges for target {target_id!r}"
                    )
            frozen_groups[target_id] = ordered
        self._by_target = MappingProxyType(frozen_groups)

    def versions_for(self, target_id: str) -> tuple[EffectiveVersion[T], ...]:
        _identifier("target_id", target_id)
        return self._by_target.get(target_id, ())

    def at(self, target_id: str, event_time: datetime) -> EffectiveVersion[T] | None:
        """Return the sole version effective at an aware event time, if any."""
        _identifier("target_id", target_id)
        instant = _jakarta_time("event_time", event_time)
        for version in self.versions_for(target_id):
            if version.effective_start <= instant and (
                version.effective_end is None or instant < version.effective_end
            ):
                return version
        return None
