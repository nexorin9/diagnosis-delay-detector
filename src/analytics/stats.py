"""Statistics collector for delay analysis."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.detection.delay_detector import DelayCase
from src.attribution.classifier import AttributionResult


@dataclass
class DelayStatistics:
    """Statistics for delay analysis."""
    total_cases: int = 0
    delayed_cases: int = 0
    delay_rate: float = 0.0
    avg_delay_days: float = 0.0
    max_delay_days: int = 0
    min_delay_days: int = 0
    by_severity: Dict[str, int] = field(default_factory=dict)
    by_department: Dict[str, int] = field(default_factory=dict)
    by_doctor: Dict[str, int] = field(default_factory=dict)
    by_attribution: Dict[str, int] = field(default_factory=dict)


class StatisticsCollector:
    """Collects and computes statistics from delay cases."""

    def __init__(self):
        """Initialize statistics collector."""
        self._reset()

    def _reset(self) -> None:
        """Reset internal state."""
        self.total_cases = 0
        self.delayed_cases: List[DelayCase] = []
        self.attribution_results: List[AttributionResult] = []

    def add_delay_cases(self, cases: List[DelayCase]) -> None:
        """Add delay cases for statistics.

        Args:
            cases: List of DelayCase objects
        """
        self.delayed_cases.extend(cases)
        self.total_cases += len(cases)

    def add_attribution_results(self, results: List[AttributionResult]) -> None:
        """Add attribution results for statistics.

        Args:
            results: List of AttributionResult objects
        """
        self.attribution_results.extend(results)

    def compute(self) -> DelayStatistics:
        """Compute statistics from accumulated data.

        Returns:
            DelayStatistics object
        """
        stats = DelayStatistics()
        stats.total_cases = self.total_cases
        stats.delayed_cases = len(self.delayed_cases)

        if self.total_cases > 0:
            stats.delay_rate = stats.delayed_cases / self.total_cases * 100

        if self.delayed_cases:
            delay_days_list = [dc.delay_days for dc in self.delayed_cases]
            stats.avg_delay_days = sum(delay_days_list) / len(delay_days_list)
            stats.max_delay_days = max(delay_days_list)
            stats.min_delay_days = min(delay_days_list)

            # By severity
            for dc in self.delayed_cases:
                severity = dc.severity
                stats.by_severity[severity] = stats.by_severity.get(severity, 0) + 1

            # By department
            for dc in self.delayed_cases:
                dept = dc.case.department or "未知"
                stats.by_department[dept] = stats.by_department.get(dept, 0) + 1

            # By doctor
            for dc in self.delayed_cases:
                doctor = dc.case.attending_doctor or "未知"
                stats.by_doctor[doctor] = stats.by_doctor.get(doctor, 0) + 1

        # By attribution
        for result in self.attribution_results:
            attr_type = result.attribution_type.value
            stats.by_attribution[attr_type] = stats.by_attribution.get(attr_type, 0) + 1

        return stats

    def get_summary_dict(self) -> Dict[str, Any]:
        """Get statistics as a dictionary.

        Returns:
            Dictionary of statistics
        """
        stats = self.compute()
        return {
            "total_cases": stats.total_cases,
            "delayed_cases": stats.delayed_cases,
            "delay_rate": f"{stats.delay_rate:.1f}%",
            "avg_delay_days": f"{stats.avg_delay_days:.1f}天",
            "max_delay_days": f"{stats.max_delay_days}天",
            "min_delay_days": f"{stats.min_delay_days}天",
            "by_severity": stats.by_severity,
            "by_department": stats.by_department,
            "by_doctor": stats.by_doctor,
            "by_attribution": stats.by_attribution,
        }
