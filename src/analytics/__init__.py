"""Analytics module for statistics aggregation."""

from src.analytics.stats import StatisticsCollector
from src.analytics.aggregators import (
    DepartmentAggregator,
    DoctorAggregator,
    TimeAggregator,
    MultiDimensionAggregator,
)

__all__ = [
    "StatisticsCollector",
    "DepartmentAggregator",
    "DoctorAggregator",
    "TimeAggregator",
    "MultiDimensionAggregator",
]