"""
Delay detection engine - core logic for detecting diagnosis delays.
"""
from dataclasses import dataclass
from datetime import date, datetime
from typing import List, Optional, Dict, Any

from src.models.case_record import CaseRecord
from src.detection.thresholds import ThresholdConfig, get_threshold_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class DelayCase:
    """Represents a delayed case with detection metadata."""
    case: CaseRecord
    delay_days: int
    detection_threshold: int
    severity: str  # "mild", "moderate", "severe"
    detection_date: datetime

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "case_id": self.case.case_id,
            "department": self.case.department,
            "attending_doctor": self.case.attending_doctor,
            "admission_date": self.case.admission_date.isoformat() if self.case.admission_date else None,
            "diagnosis_date": self.case.diagnosis_date.isoformat() if self.case.diagnosis_date else None,
            "discharge_date": self.case.discharge_date.isoformat() if self.case.discharge_date else None,
            "discharge_diagnosis": self.case.discharge_diagnosis,
            "delay_days": self.delay_days,
            "threshold": self.detection_threshold,
            "severity": self.severity,
            "detection_date": self.detection_date.isoformat(),
        }


class DelayDetector:
    """Core delay detection engine."""

    def __init__(self, config: Optional[ThresholdConfig] = None):
        """Initialize detector with threshold configuration.

        Args:
            config: Threshold configuration. Uses defaults if not provided.
        """
        self.config = config or get_threshold_config()
        self._last_detection_date = datetime.now()

    def calculate_delay(self, case: CaseRecord) -> int:
        """Calculate delay days from admission to diagnosis.

        Args:
            case: Case record to analyze

        Returns:
            Number of days between admission and diagnosis
        """
        if case.admission_date is None or case.diagnosis_date is None:
            return 0

        delta = case.diagnosis_date - case.admission_date
        return max(0, delta.days)

    def is_delayed(self, case: CaseRecord) -> bool:
        """Check if a case is considered delayed.

        Args:
            case: Case record to check

        Returns:
            True if diagnosis delay exceeds threshold
        """
        if case.admission_date is None or case.diagnosis_date is None:
            return False

        delay_days = self.calculate_delay(case)
        return delay_days > self.config.default_threshold

    def detect_delay(self, case: CaseRecord) -> Optional[DelayCase]:
        """Detect if a case has diagnosis delay and return DelayCase if so.

        Args:
            case: Case record to analyze

        Returns:
            DelayCase if delay detected, None otherwise
        """
        if case.admission_date is None or case.diagnosis_date is None:
            return None

        delay_days = self.calculate_delay(case)

        if delay_days <= self.config.default_threshold:
            return None

        # Determine severity
        if delay_days <= self.config.mild_threshold:
            severity = "mild"
        elif delay_days <= self.config.moderate_threshold:
            severity = "moderate"
        else:
            severity = "severe"

        return DelayCase(
            case=case,
            delay_days=delay_days,
            detection_threshold=self.config.default_threshold,
            severity=severity,
            detection_date=datetime.now(),
        )

    def detect_all(self, cases: List[CaseRecord]) -> List[DelayCase]:
        """Detect delays in a list of case records.

        Args:
            cases: List of case records to analyze

        Returns:
            List of DelayCase objects for cases with detected delays
        """
        delayed_cases = []
        for case in cases:
            delay_case = self.detect_delay(case)
            if delay_case is not None:
                delayed_cases.append(delay_case)

        logger.info(f"Detected {len(delayed_cases)} delayed cases out of {len(cases)} total")
        return delayed_cases

    def filter_by_threshold(self, cases: List[CaseRecord], threshold: int) -> List[CaseRecord]:
        """Filter cases by custom delay threshold.

        Args:
            cases: List of case records
            threshold: Custom threshold in days

        Returns:
            Cases where diagnosis delay exceeds threshold
        """
        filtered = []
        for case in cases:
            if case.admission_date is None or case.diagnosis_date is None:
                continue
            delay_days = self.calculate_delay(case)
            if delay_days > threshold:
                filtered.append(case)
        return filtered

    def filter_by_department(
        self, cases: List[DelayCase], department: str
    ) -> List[DelayCase]:
        """Filter delayed cases by department.

        Args:
            cases: List of DelayCase objects
            department: Department name to filter by

        Returns:
            Filtered DelayCase list
        """
        return [dc for dc in cases if dc.case.department == department]

    def filter_by_doctor(
        self, cases: List[DelayCase], doctor: str
    ) -> List[DelayCase]:
        """Filter delayed cases by attending doctor.

        Args:
            cases: List of DelayCase objects
            doctor: Doctor name to filter by

        Returns:
            Filtered DelayCase list
        """
        return [dc for dc in cases if dc.case.attending_doctor == doctor]

    def filter_by_date_range(
        self,
        cases: List[DelayCase],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[DelayCase]:
        """Filter delayed cases by admission date range.

        Args:
            cases: List of DelayCase objects
            start_date: Start date (inclusive)
            end_date: End date (inclusive)

        Returns:
            Filtered DelayCase list
        """
        filtered = []
        for dc in cases:
            adm_date = dc.case.admission_date
            if adm_date is None:
                continue
            if start_date and adm_date < start_date:
                continue
            if end_date and adm_date > end_date:
                continue
            filtered.append(dc)
        return filtered

    def filter_by_severity(
        self, cases: List[DelayCase], severity: str
    ) -> List[DelayCase]:
        """Filter delayed cases by severity level.

        Args:
            cases: List of DelayCase objects
            severity: Severity level ("mild", "moderate", "severe")

        Returns:
            Filtered DelayCase list
        """
        return [dc for dc in cases if dc.severity == severity]

    def get_delay_statistics(self, cases: List[DelayCase]) -> Dict[str, Any]:
        """Calculate statistics for delayed cases.

        Args:
            cases: List of DelayCase objects

        Returns:
            Dictionary with delay statistics
        """
        if not cases:
            return {
                "total_delayed": 0,
                "avg_delay_days": 0,
                "max_delay_days": 0,
                "min_delay_days": 0,
                "by_severity": {"mild": 0, "moderate": 0, "severe": 0},
                "by_department": {},
            }

        delay_days_list = [dc.delay_days for dc in cases]
        avg_delay = sum(delay_days_list) / len(delay_days_list)

        by_severity = {"mild": 0, "moderate": 0, "severe": 0}
        for dc in cases:
            by_severity[dc.severity] += 1

        by_department: Dict[str, int] = {}
        for dc in cases:
            dept = dc.case.department or "Unknown"
            by_department[dept] = by_department.get(dept, 0) + 1

        return {
            "total_delayed": len(cases),
            "avg_delay_days": round(avg_delay, 1),
            "max_delay_days": max(delay_days_list),
            "min_delay_days": min(delay_days_list),
            "by_severity": by_severity,
            "by_department": by_department,
        }
