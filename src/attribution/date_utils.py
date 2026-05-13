"""Date utility functions for the attribution module."""

from datetime import datetime, timedelta
from typing import List, Optional, Union


def parse_check_date(date_str: str) -> Optional[datetime]:
    """Parse check report date string.

    Args:
        date_str: Date string from check report

    Returns:
        Parsed datetime or None if parsing fails
    """
    if not date_str or not date_str.strip():
        return None

    date_str = date_str.strip()

    # Common formats for check reports
    formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y年%m月%d日",
        "%Y.%m.%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y/%m/%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y/%m/%d %H:%M",
        "%m/%d/%Y",
        "%d/%m/%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    return None


def days_since(date: Union[datetime, str]) -> Optional[int]:
    """Calculate days since a date.

    Args:
        date: Date to calculate from

    Returns:
        Number of days since date, or None if parsing fails
    """
    if isinstance(date, str):
        date = parse_check_date(date)
    if date is None:
        return None

    delta = datetime.now() - date
    return delta.days


def days_until(date: Union[datetime, str]) -> Optional[int]:
    """Calculate days until a date.

    Args:
        date: Date to calculate to

    Returns:
        Number of days until date, or None if parsing fails
    """
    if isinstance(date, str):
        date = parse_check_date(date)
    if date is None:
        return None

    delta = date - datetime.now()
    return delta.days


def is_within_days(date: Union[datetime, str], days: int) -> bool:
    """Check if a date is within a number of days from now.

    Args:
        date: Date to check
        days: Number of days threshold

    Returns:
        True if date is within days of now
    """
    if isinstance(date, str):
        date = parse_check_date(date)
    if date is None:
        return False

    delta = abs((datetime.now() - date).days)
    return delta <= days


def format_days_range(start_date: datetime, end_date: datetime) -> str:
    """Format a date range as a human-readable string.

    Args:
        start_date: Start date
        end_date: End date

    Returns:
        Formatted string like "3天" or "1周2天"
    """
    delta = end_date - start_date
    days = delta.days

    if days < 7:
        return f"{days}天"
    elif days < 30:
        weeks = days // 7
        remaining_days = days % 7
        if remaining_days == 0:
            return f"{weeks}周"
        return f"{weeks}周{remaining_days}天"
    else:
        months = days // 30
        remaining_days = days % 30
        if remaining_days == 0:
            return f"{months}月"
        return f"{months}月{remaining_days}天"


def sort_dates(dates: List[Union[datetime, str]]) -> List[datetime]:
    """Sort a list of dates.

    Args:
        dates: List of date strings or datetime objects

    Returns:
        Sorted list of datetime objects
    """
    parsed = []
    for d in dates:
        if isinstance(d, str):
            parsed.append(parse_check_date(d))
        else:
            parsed.append(d)

    return sorted([p for p in parsed if p is not None])
