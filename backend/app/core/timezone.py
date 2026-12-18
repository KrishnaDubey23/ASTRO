"""Convert a civil birth time to UTC with the IANA timezone database.

Ambiguous and skipped local times are rejected. The engine does not pick
an offset when daylight-saving rules make more than one instant possible.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class TimezoneError(Exception):
    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


@dataclass(frozen=True)
class CivilTime:
    timezone: str
    local: datetime
    utc: datetime
    offset: timedelta
    daylight_saving: bool

    @property
    def offset_label(self) -> str:
        return format_offset(self.offset)


def format_offset(offset: timedelta) -> str:
    total = int(offset.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    hours, remainder = divmod(total, 3600)
    minutes = remainder // 60
    return f"{sign}{hours:02d}:{minutes:02d}"


def convert_birth_time(birth_date: date, birth_time: time, timezone_name: str) -> CivilTime:
    try:
        zone = ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise TimezoneError(
            f"Unknown IANA timezone identifier: {timezone_name}.",
            "invalid_timezone",
        ) from exc

    naive = datetime(
        birth_date.year,
        birth_date.month,
        birth_date.day,
        birth_time.hour,
        birth_time.minute,
        birth_time.second,
    )
    earlier = naive.replace(tzinfo=zone, fold=0)
    later = naive.replace(tzinfo=zone, fold=1)
    earlier_offset = earlier.utcoffset()
    later_offset = later.utcoffset()
    if earlier_offset is None or later_offset is None:
        raise TimezoneError(
            f"No UTC offset is defined for {timezone_name} on {naive.isoformat()}.",
            "invalid_timezone",
        )
    earlier_exists = earlier.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) == naive
    later_exists = later.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) == naive
    if not earlier_exists and not later_exists:
        raise TimezoneError(
            f"{naive.isoformat()} does not exist in {timezone_name} because the civil clock skipped it. "
            "No nearby time was substituted.",
            "nonexistent_time",
        )
    if earlier_exists and later_exists and earlier_offset != later_offset:
        raise TimezoneError(
            f"{naive.isoformat()} happens twice in {timezone_name}. "
            f"The offsets are UTC{format_offset(earlier_offset)} and UTC{format_offset(later_offset)}. "
            "The birth instant was not chosen automatically.",
            "ambiguous_time",
        )

    chosen = earlier if earlier_exists else later
    utc = chosen.astimezone(timezone.utc)
    offset = chosen.utcoffset()
    if offset is None:
        raise TimezoneError(
            f"No UTC offset is defined for {timezone_name} on {naive.isoformat()}.",
            "invalid_timezone",
        )
    daylight = chosen.dst()
    return CivilTime(
        timezone=timezone_name,
        local=chosen,
        utc=utc,
        offset=offset,
        daylight_saving=bool(daylight and daylight.total_seconds() != 0),
    )
