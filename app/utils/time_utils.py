from __future__ import annotations

from datetime import datetime, date
from typing import Optional, Tuple


SUPPORTED_DATE_FORMATS = (
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%d-%m-%Y",
    "%d/%m/%Y",
)


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    for fmt in SUPPORTED_DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    return None


def normalize_date(value: Optional[str]) -> Optional[str]:
    parsed = _parse_date(value)
    return parsed.isoformat() if parsed else value


def normalize_time_window(
    window: Optional[Tuple[str, str]]
) -> Optional[Tuple[str, str]]:
    if not window:
        return None
    start_raw, end_raw = window
    start = normalize_date(start_raw)
    end = normalize_date(end_raw)
    if start and end:
        start_date = _parse_date(start)
        end_date = _parse_date(end)
        if start_date and end_date and end_date < start_date:
            start, end = end, start
    return (start, end)


def resolve_time_window(
    time: Optional[str],
    time_window: Optional[Tuple[str, str]],
) -> Tuple[Optional[date], Optional[date]]:
    if time_window:
        start_raw, end_raw = time_window
        start = _parse_date(start_raw)
        end = _parse_date(end_raw)
        if start and end and end < start:
            start, end = end, start
        return start, end
    if time:
        point = _parse_date(time)
        return point, point
    return None, None


def time_windows_overlap(
    a_start: Optional[date],
    a_end: Optional[date],
    b_start: Optional[date],
    b_end: Optional[date],
) -> bool:
    if not a_start or not a_end or not b_start or not b_end:
        return False
    return not (a_end < b_start or b_end < a_start)


def format_time_window(
    time: Optional[str],
    time_window: Optional[Tuple[str, str]],
) -> str:
    if time_window:
        start, end = time_window
        if start and end:
            return f"{start} to {end}"
    if time:
        return time
    return "unknown time"
