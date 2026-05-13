"""
Attribution rules for delay classification.
"""
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Any, Dict, Optional

from src.models.case_record import CaseRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AttributionType(Enum):
    """Types of delay attribution."""
    CHECK_WAITING = "检查等待"       # 检验/检查报告日期晚于确诊日期
    COMPLEX_CONDITION = "病情复杂"   # 有多个疑似诊断
    PHYSICIAN_NEGLECT = "医师疏忽"    # 无合理理由的延迟
    UNKNOWN = "未知原因"             # 无法归因


@dataclass
class AttributionRule:
    """A rule for attributing diagnosis delay."""
    rule_id: str
    attribution_type: AttributionType
    description: str
    check_function: Any  # Callable that returns True if rule applies

    def __post_init__(self):
        # Ensure description is in Chinese for consistency
        if not self.description:
            self.description = self.attribution_type.value


class AttributionRuleEngine:
    """Engine for evaluating attribution rules."""

    def __init__(self):
        self._rules: Dict[AttributionType, list] = {
            AttributionType.CHECK_WAITING: [],
            AttributionType.COMPLEX_CONDITION: [],
            AttributionType.PHYSICIAN_NEGLECT: [],
            AttributionType.UNKNOWN: [],
        }

    def register_rule(self, rule: AttributionRule) -> None:
        """Register a new attribution rule.

        Args:
            rule: AttributionRule to register
        """
        self._rules[rule.attribution_type].append(rule)
        logger.debug(f"Registered rule: {rule.rule_id} for {rule.attribution_type.value}")

    def evaluate(self, case: CaseRecord, delay_days: int, context: Optional[Dict[str, Any]] = None) -> AttributionType:
        """Evaluate which attribution type applies to a delayed case.

        Args:
            case: Case record to evaluate
            delay_days: Number of delay days
            context: Additional context (e.g., check report dates)

        Returns:
            AttributionType indicating the likely cause of delay
        """
        context = context or {}

        # Priority order: check waiting > complex condition > physician neglect > unknown
        # Check waiting: exam/lab report dates come after diagnosis date
        if AttributionType.CHECK_WAITING in self._rules:
            for rule in self._rules[AttributionType.CHECK_WAITING]:
                try:
                    if rule.check_function(case, delay_days, context):
                        logger.debug(f"Case {case.case_id} matched rule {rule.rule_id}: {rule.description}")
                        return AttributionType.CHECK_WAITING
                except Exception as e:
                    logger.warning(f"Rule {rule.rule_id} evaluation error: {e}")

        # Complex condition: multiple suspected diagnoses
        if AttributionType.COMPLEX_CONDITION in self._rules:
            for rule in self._rules[AttributionType.COMPLEX_CONDITION]:
                try:
                    if rule.check_function(case, delay_days, context):
                        logger.debug(f"Case {case.case_id} matched rule {rule.rule_id}: {rule.description}")
                        return AttributionType.COMPLEX_CONDITION
                except Exception as e:
                    logger.warning(f"Rule {rule.rule_id} evaluation error: {e}")

        # Physician neglect: no reasonable justification
        if AttributionType.PHYSICIAN_NEGLECT in self._rules:
            for rule in self._rules[AttributionType.PHYSICIAN_NEGLECT]:
                try:
                    if rule.check_function(case, delay_days, context):
                        logger.debug(f"Case {case.case_id} matched rule {rule.rule_id}: {rule.description}")
                        return AttributionType.PHYSICIAN_NEGLECT
                except Exception as e:
                    logger.warning(f"Rule {rule.rule_id} evaluation error: {e}")

        return AttributionType.UNKNOWN


def create_check_waiting_rule(
    case: CaseRecord,
    delay_days: int,
    context: Dict[str, Any]
) -> bool:
    """Check if delay is due to waiting for test/exam results.

    This rule triggers when:
    - The case has associated test report dates
    - At least one test report date is after the diagnosis date

    Args:
        case: Case record
        delay_days: Number of delay days
        context: Context with check_report_dates list

    Returns:
        True if delay is attributed to check waiting
    """
    check_dates = context.get("check_report_dates", [])
    if not check_dates:
        return False

    diagnosis_date = case.diagnosis_date
    if diagnosis_date is None:
        return False

    for check_date in check_dates:
        if isinstance(check_date, str):
            try:
                check_date = datetime.strptime(check_date, "%Y-%m-%d").date()
            except ValueError:
                continue

        if check_date > diagnosis_date:
            return True

    return False


def create_complex_condition_rule(
    case: CaseRecord,
    delay_days: int,
    context: Dict[str, Any]
) -> bool:
    """Check if delay is due to complex medical condition.

    This rule triggers when:
    - The diagnosis contains multiple uncertain/pending indicators
    - There are multiple suspected diagnoses mentioned

    Args:
        case: Case record
        delay_days: Number of delay days
        context: Additional context

    Returns:
        True if delay is attributed to complex condition
    """
    diagnosis = case.discharge_diagnosis or ""

    # Indicators of complex/uncertain condition
    complex_indicators = [
        "待排", "待查", "疑似", "可能", "不排除",
        "多发", "多处", "多个", "复合", "复杂",
        "疑难", "危重", "罕见"
    ]

    # Count how many complex indicators appear
    indicator_count = sum(1 for ind in complex_indicators if ind in diagnosis)

    # If multiple indicators or explicit mention of complexity, attribute to complex condition
    if indicator_count >= 2:
        return True

    # Single indicator but long delay (more than moderate threshold)
    if indicator_count >= 1 and delay_days > 7:
        return True

    return False


def create_physician_neglect_rule(
    case: CaseRecord,
    delay_days: int,
    context: Dict[str, Any]
) -> bool:
    """Check if delay is due to physician neglect.

    This rule triggers when:
    - Delay is significant (> 7 days)
    - No test report dates that would explain the delay
    - No complex condition indicators
    - No reasonable justification in the record

    Args:
        case: Case record
        delay_days: Number of delay days
        context: Additional context

    Returns:
        True if delay is attributed to physician neglect
    """
    # If delay is less than 7 days, cannot definitively say neglect
    if delay_days <= 7:
        return False

    # If there are check report dates that could explain it, not neglect
    check_dates = context.get("check_report_dates", [])
    if check_dates:
        return False

    # If diagnosis contains complex indicators, likely not neglect
    diagnosis = case.discharge_diagnosis or ""
    complex_indicators = ["待排", "待查", "疑似", "可能", "不排除", "多发", "复杂", "疑难"]
    if any(ind in diagnosis for ind in complex_indicators):
        return False

    # All other factors ruled out, and significant delay = potential neglect
    return True


def create_default_rules() -> AttributionRuleEngine:
    """Create the default attribution rule engine with standard rules.

    Returns:
        Configured AttributionRuleEngine
    """
    engine = AttributionRuleEngine()

    # Check waiting rules
    engine.register_rule(AttributionRule(
        rule_id="CW001",
        attribution_type=AttributionType.CHECK_WAITING,
        description="检查报告日期晚于确诊日期",
        check_function=create_check_waiting_rule
    ))

    # Complex condition rules
    engine.register_rule(AttributionRule(
        rule_id="CC001",
        attribution_type=AttributionType.COMPLEX_CONDITION,
        description="多个疑似诊断或复杂病情描述",
        check_function=create_complex_condition_rule
    ))

    # Physician neglect rules
    engine.register_rule(AttributionRule(
        rule_id="PN001",
        attribution_type=AttributionType.PHYSICIAN_NEGLECT,
        description="无合理理由的显著延迟",
        check_function=create_physician_neglect_rule
    ))

    return engine
