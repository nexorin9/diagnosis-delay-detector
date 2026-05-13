"""
Attribution classifier for diagnosis delays.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional

from src.attribution.rules import (
    AttributionRuleEngine,
    AttributionType,
    create_default_rules,
)
from src.detection.delay_detector import DelayCase
from src.models.case_record import CaseRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class AttributionResult:
    """Result of attribution classification."""
    case: CaseRecord
    delay_days: int
    attribution_type: AttributionType
    attribution_description: str
    confidence: float  # 0.0 to 1.0
    classification_date: datetime
    details: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "case_id": self.case.case_id,
            "department": self.case.department,
            "attending_doctor": self.case.attending_doctor,
            "admission_date": self.case.admission_date.isoformat() if self.case.admission_date else None,
            "diagnosis_date": self.case.diagnosis_date.isoformat() if self.case.diagnosis_date else None,
            "delay_days": self.delay_days,
            "attribution_type": self.attribution_type.value,
            "attribution_description": self.attribution_description,
            "confidence": self.confidence,
            "classification_date": self.classification_date.isoformat(),
            "details": self.details,
        }


@dataclass
class ClassificationSummary:
    """Summary of attribution classifications."""
    total_cases: int
    by_type: Dict[str, int]
    avg_confidence: float
    high_confidence_count: int  # confidence >= 0.8


class AttributionClassifier:
    """Classifier for attributing diagnosis delays to causes."""

    def __init__(self, rule_engine: Optional[AttributionRuleEngine] = None):
        """Initialize classifier with rule engine.

        Args:
            rule_engine: Rule engine to use. Uses default if not provided.
        """
        self.rule_engine = rule_engine or create_default_rules()
        self._last_classification_date = datetime.now()

    def classify_single(
        self,
        case: CaseRecord,
        delay_days: int,
        context: Optional[Dict[str, Any]] = None
    ) -> AttributionResult:
        """Classify a single delayed case.

        Args:
            case: Case record to classify
            delay_days: Number of delay days
            context: Additional context (check report dates, etc.)

        Returns:
            AttributionResult
        """
        context = context or {}
        attribution_type = self.rule_engine.evaluate(case, delay_days, context)

        # Calculate confidence based on how definitive the rule match is
        confidence = self._calculate_confidence(attribution_type, context)

        # Get description from the matching rule
        description = attribution_type.value

        return AttributionResult(
            case=case,
            delay_days=delay_days,
            attribution_type=attribution_type,
            attribution_description=description,
            confidence=confidence,
            classification_date=datetime.now(),
            details={"context_keys": list(context.keys())},
        )

    def classify_batch(
        self,
        delay_cases: List[DelayCase],
        context_map: Optional[Dict[str, Dict[str, Any]]] = None
    ) -> List[AttributionResult]:
        """Classify a batch of delayed cases.

        Args:
            delay_cases: List of DelayCase objects
            context_map: Optional map of case_id -> context dict

        Returns:
            List of AttributionResult objects
        """
        context_map = context_map or {}
        results = []

        for dc in delay_cases:
            context = context_map.get(dc.case.case_id, {})
            result = self.classify_single(dc.case, dc.delay_days, context)
            results.append(result)

        logger.info(f"Classified {len(results)} delayed cases")
        return results

    def get_summary(
        self, results: List[AttributionResult]
    ) -> ClassificationSummary:
        """Generate summary statistics from classification results.

        Args:
            results: List of AttributionResult objects

        Returns:
            ClassificationSummary
        """
        if not results:
            return ClassificationSummary(
                total_cases=0,
                by_type={},
                avg_confidence=0.0,
                high_confidence_count=0,
            )

        by_type: Dict[str, int] = {}
        total_confidence = 0.0
        high_conf_count = 0

        for result in results:
            type_key = result.attribution_type.value
            by_type[type_key] = by_type.get(type_key, 0) + 1
            total_confidence += result.confidence
            if result.confidence >= 0.8:
                high_conf_count += 1

        return ClassificationSummary(
            total_cases=len(results),
            by_type=by_type,
            avg_confidence=total_confidence / len(results),
            high_confidence_count=high_conf_count,
        )

    def _calculate_confidence(
        self,
        attribution_type: AttributionType,
        context: Dict[str, Any]
    ) -> float:
        """Calculate confidence score for an attribution.

        Args:
            attribution_type: The attributed type
            context: Context dictionary

        Returns:
            Confidence score between 0.0 and 1.0
        """
        # Check waiting with actual check dates = high confidence
        if attribution_type == AttributionType.CHECK_WAITING:
            if context.get("check_report_dates"):
                return 0.9
            return 0.6

        # Complex condition with indicators = moderate-high confidence
        if attribution_type == AttributionType.COMPLEX_CONDITION:
            return 0.7

        # Physician neglect = lower confidence (could be other reasons)
        if attribution_type == AttributionType.PHYSICIAN_NEGLECT:
            return 0.5

        # Unknown = low confidence
        return 0.3


# Alias for backward compatibility
DelayAttributor = AttributionClassifier
