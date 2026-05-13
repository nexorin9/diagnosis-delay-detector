"""Multi-dimensional aggregators for statistics."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Callable

from src.detection.delay_detector import DelayCase
from src.attribution.classifier import AttributionResult


@dataclass
class AggregationResult:
    """Result of an aggregation operation."""
    dimension: str
    groups: Dict[str, Any]
    total_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "dimension": self.dimension,
            "groups": self.groups,
            "total_count": self.total_count,
        }


class BaseAggregator:
    """Base class for aggregators."""

    def __init__(self):
        """Initialize aggregator."""
        self._data: List[DelayCase] = []

    def add(self, cases: List[DelayCase]) -> None:
        """Add cases for aggregation."""
        self._data.extend(cases)

    def aggregate(self) -> AggregationResult:
        """Perform aggregation."""
        raise NotImplementedError


class DepartmentAggregator(BaseAggregator):
    """Aggregates statistics by department."""

    def aggregate(self) -> AggregationResult:
        """Aggregate by department.

        Returns:
            AggregationResult with department breakdown
        """
        groups: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "delayed_count": 0,
            "avg_delay_days": 0,
            "total_delay_days": 0,
        })

        for dc in self._data:
            dept = dc.case.department or "未知"
            groups[dept]["count"] += 1
            groups[dept]["delayed_count"] += 1
            groups[dept]["total_delay_days"] += dc.delay_days

        # Calculate averages
        for dept, data in groups.items():
            if data["delayed_count"] > 0:
                data["avg_delay_days"] = data["total_delay_days"] / data["delayed_count"]

        total = sum(g["delayed_count"] for g in groups.values())
        return AggregationResult(
            dimension="department",
            groups=dict(groups),
            total_count=total,
        )


class DoctorAggregator(BaseAggregator):
    """Aggregates statistics by doctor."""

    def aggregate(self) -> AggregationResult:
        """Aggregate by doctor.

        Returns:
            AggregationResult with doctor breakdown
        """
        groups: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "delayed_count": 0,
            "avg_delay_days": 0,
            "total_delay_days": 0,
        })

        for dc in self._data:
            doctor = dc.case.attending_doctor or "未知"
            groups[doctor]["count"] += 1
            groups[doctor]["delayed_count"] += 1
            groups[doctor]["total_delay_days"] += dc.delay_days

        # Calculate averages
        for doctor, data in groups.items():
            if data["delayed_count"] > 0:
                data["avg_delay_days"] = data["total_delay_days"] / data["delayed_count"]

        total = sum(g["delayed_count"] for g in groups.values())
        return AggregationResult(
            dimension="doctor",
            groups=dict(groups),
            total_count=total,
        )


class TimeAggregator(BaseAggregator):
    """Aggregates statistics by time period."""

    def __init__(self, time_unit: str = "month"):
        """Initialize time aggregator.

        Args:
            time_unit: Time unit for aggregation ("day", "week", "month", "year")
        """
        super().__init__()
        self.time_unit = time_unit

    def _get_time_key(self, date: datetime) -> str:
        """Get time key for a date."""
        if self.time_unit == "day":
            return date.strftime("%Y-%m-%d")
        elif self.time_unit == "week":
            return date.strftime("%Y-W%V")
        elif self.time_unit == "month":
            return date.strftime("%Y-%m")
        elif self.time_unit == "year":
            return date.strftime("%Y")
        return date.strftime("%Y-%m-%d")

    def aggregate(self) -> AggregationResult:
        """Aggregate by time period.

        Returns:
            AggregationResult with time breakdown
        """
        groups: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "delayed_count": 0,
            "avg_delay_days": 0,
            "total_delay_days": 0,
        })

        for dc in self._data:
            if dc.case.admission_date:
                key = self._get_time_key(dc.case.admission_date)
                groups[key]["count"] += 1
                groups[key]["delayed_count"] += 1
                groups[key]["total_delay_days"] += dc.delay_days

        # Calculate averages
        for key, data in groups.items():
            if data["delayed_count"] > 0:
                data["avg_delay_days"] = data["total_delay_days"] / data["delayed_count"]

        total = sum(g["delayed_count"] for g in groups.values())
        return AggregationResult(
            dimension=f"time_{self.time_unit}",
            groups=dict(groups),
            total_count=total,
        )


class MultiDimensionAggregator:
    """Aggregates across multiple dimensions."""

    def __init__(self):
        """Initialize multi-dimension aggregator."""
        self._cases: List[DelayCase] = []
        self._results: List[AttributionResult] = []
        self._aggregators = {
            "department": DepartmentAggregator(),
            "doctor": DoctorAggregator(),
            "time": TimeAggregator("month"),
        }

    def add_cases(self, cases: List[DelayCase]) -> None:
        """Add delay cases."""
        self._cases.extend(cases)
        for agg in self._aggregators.values():
            agg.add(cases)

    def add_attributions(self, results: List[AttributionResult]) -> None:
        """Add attribution results."""
        self._results.extend(results)

    def aggregate_by(self, dimension: str) -> AggregationResult:
        """Aggregate by specific dimension.

        Args:
            dimension: Dimension name ("department", "doctor", "time")

        Returns:
            AggregationResult
        """
        if dimension in self._aggregators:
            return self._aggregators[dimension].aggregate()

        raise ValueError(f"Unknown dimension: {dimension}")

    def aggregate_all(self) -> Dict[str, AggregationResult]:
        """Aggregate by all dimensions.

        Returns:
            Dictionary of dimension -> AggregationResult
        """
        return {
            dim: agg.aggregate()
            for dim, agg in self._aggregators.items()
        }
