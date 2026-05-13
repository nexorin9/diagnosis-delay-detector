"""Date parsing utilities for various date formats."""

import re
from datetime import datetime, timedelta
from typing import Optional, Union


# Common date formats in Chinese hospital CSVs
DATE_FORMATS = [
    "%Y-%m-%d",
    "%Y/%m/%d",
    "%Y年%m月%d日",
    "%Y.%m.%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%Y%m%d",
    "%m/%d/%Y",
    "%m-%d-%Y",
    "%Y-%m-%d %H:%M:%S",
    "%Y/%m/%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y/%m/%d %H:%M",
]


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse date string with multiple format support.

    Args:
        date_str: Date string to parse

    Returns:
        datetime object or None if parsing fails
    """
    if not date_str or not date_str.strip():
        return None

    date_str = date_str.strip()

    # Try each format
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    # Try flexible parsing with regex cleanup
    # Remove Chinese characters
    cleaned = re.sub(r"[\u4e00-\u9fff]", "", date_str)
    cleaned = cleaned.replace("年", "-").replace("月", "-").replace("日", "")
    cleaned = cleaned.replace("/", "-").replace(".", "-")
    cleaned = cleaned.strip("-_ ")

    # Try common formats again on cleaned string
    for fmt in ["%Y-%m-%d", "%Y%m%d", "%d-%m-%Y", "%m-%d-%Y"]:
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue

    return None


def days_between(date1: Union[datetime, str], date2: Union[datetime, str]) -> Optional[int]:
    """Calculate days between two dates.

    Args:
        date1: First date (datetime or string)
        date2: Second date (datetime or string)

    Returns:
        Number of days between dates, or None if parsing fails
    """
    if isinstance(date1, str):
        date1 = parse_date(date1)
    if isinstance(date2, str):
        date2 = parse_date(date2)

    if date1 is None or date2 is None:
        return None

    delta = date2 - date1
    return delta.days


def add_business_days(start_date: datetime, days: int) -> datetime:
    """Add business days (excluding weekends).

    Args:
        start_date: Starting date
        days: Number of business days to add

    Returns:
        Resulting date
    """
    current = start_date
    while days > 0:
        current += timedelta(days=1)
        if current.weekday() < 5:  # Monday to Friday
            days -= 1
    return current


def is_weekend(date: datetime) -> bool:
    """Check if date is weekend.

    Args:
        date: Date to check

    Returns:
        True if Saturday or Sunday
    """
    return date.weekday() >= 5


def format_date(date: datetime, fmt: str = "%Y-%m-%d") -> str:
    """Format datetime as string.

    Args:
        date: datetime to format
        fmt: Output format

    Returns:
        Formatted date string
    """
    return date.strftime(fmt)
