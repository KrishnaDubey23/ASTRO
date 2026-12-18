"""Civil time is converted with IANA rules, including daylight saving.

India is not used as a default. An ambiguous or skipped local time is rejected.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

import pytest

from app.core.timezone import TimezoneError, convert_birth_time


def test_kolkata_and_new_york_do_not_share_an_offset() -> None:
    india = convert_birth_time(date(2000, 1, 1), time(12, 0), "Asia/Kolkata")
    winter = convert_birth_time(date(2000, 1, 1), time(12, 0), "America/New_York")
    summer = convert_birth_time(date(2020, 7, 1), time(12, 0), "America/New_York")

    assert india.offset == timedelta(hours=5, minutes=30)
    assert india.utc == datetime(2000, 1, 1, 6, 30, tzinfo=timezone.utc)
    assert winter.offset == timedelta(hours=-5)
    assert winter.utc == datetime(2000, 1, 1, 17, 0, tzinfo=timezone.utc)
    assert summer.offset == timedelta(hours=-4)
    assert summer.daylight_saving is True
    assert india.offset != winter.offset


def test_indian_independence_midnight_uses_the_historical_offset() -> None:
    civil = convert_birth_time(date(1947, 8, 15), time(0, 0), "Asia/Kolkata")
    assert civil.offset == timedelta(hours=5, minutes=30)
    assert civil.utc == datetime(1947, 8, 14, 18, 30, tzinfo=timezone.utc)


def test_unknown_timezone_is_rejected() -> None:
    with pytest.raises(TimezoneError) as caught:
        convert_birth_time(date(2000, 1, 1), time(12, 0), "Not/ARealZone")
    assert caught.value.code == "invalid_timezone"


def test_ambiguous_dst_fallback_is_rejected() -> None:
    with pytest.raises(TimezoneError) as caught:
        convert_birth_time(date(2020, 11, 1), time(1, 30), "America/New_York")
    assert caught.value.code == "ambiguous_time"
    assert "UTC-04:00" in caught.value.message
    assert "UTC-05:00" in caught.value.message


def test_skipped_dst_spring_forward_is_rejected() -> None:
    with pytest.raises(TimezoneError) as caught:
        convert_birth_time(date(2020, 3, 8), time(2, 30), "America/New_York")
    assert caught.value.code == "nonexistent_time"
