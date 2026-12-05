"""CLI for inspecting simulator event-time slots only."""

import argparse
from datetime import datetime, timezone
from typing import Sequence

from src.simulator.timeline import (
    DEFAULT_CADENCE_SECONDS,
    DEFAULT_DEVICE_COUNT,
    DEFAULT_END,
    DEFAULT_SEED,
    DEFAULT_START,
    count_event_slots_for_device_count,
)


def _parse_datetime(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "expected an ISO 8601 datetime with a UTC offset"
        ) from error
    if parsed.utcoffset() is None:
        raise argparse.ArgumentTypeError(
            "datetime must include a UTC offset, for example +07:00 or Z"
        )
    return parsed


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Count simulator intervals; timestamps mark interval ends and no "
            "telemetry is generated."
        )
    )
    parser.add_argument(
        "--start",
        type=_parse_datetime,
        default=DEFAULT_START,
        help="inclusive coverage start with UTC offset (default: SPEC start)",
    )
    parser.add_argument(
        "--end",
        type=_parse_datetime,
        default=DEFAULT_END,
        help="exclusive coverage end with UTC offset (default: SPEC end)",
    )
    parser.add_argument(
        "--cadence",
        type=int,
        default=DEFAULT_CADENCE_SECONDS,
        help="event-time cadence in whole seconds (default: 1)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="seed to report for a future simulator run (default: 42)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        slot_count = count_event_slots_for_device_count(
            DEFAULT_DEVICE_COUNT,
            args.start,
            args.end,
            args.cadence,
        )
    except (TypeError, ValueError) as error:
        parser.error(str(error))

    print("Timeline/count only; no telemetry records are generated.")
    print(f"Coverage start (inclusive): {args.start.isoformat()}")
    print(f"Start UTC: {args.start.astimezone(timezone.utc).isoformat()}")
    print(f"Coverage end (exclusive): {args.end.isoformat()}")
    print(f"End UTC: {args.end.astimezone(timezone.utc).isoformat()}")
    print(
        "Event timestamps mark interval ends and are cadence-aligned in "
        "(coverage start, coverage end]."
    )
    print(f"Cadence seconds: {args.cadence}")
    print(f"Seed: {args.seed}")
    print(f"Device count from default SPEC topology: {DEFAULT_DEVICE_COUNT}")
    print(f"Logical event slots: {slot_count}")
    print("Seed is reported only; no random values or telemetry are generated.")
    return 0
