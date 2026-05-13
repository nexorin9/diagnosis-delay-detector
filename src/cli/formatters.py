"""Output formatters for CLI display."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from src.attribution.classifier import AttributionResult
from src.detection.delay_detector import DelayCase


def format_delay_case_table(delay_cases: List[DelayCase]) -> List[Dict[str, Any]]:
    """Format delay cases for table display.

    Args:
        delay_cases: List of DelayCase objects

    Returns:
        List of dictionaries for table rows
    """
    rows = []
    for dc in delay_cases:
        rows.append({
            "病案号": dc.case.case_id,
            "科室": dc.case.department or "未知",
            "主管医生": dc.case.attending_doctor or "未知",
            "入院日期": format_date(dc.case.admission_date),
            "确诊日期": format_date(dc.case.diagnosis_date),
            "延迟天数": dc.delay_days,
            "严重程度": format_severity(dc.severity),
        })
    return rows


def format_attribution_table(results: List[AttributionResult]) -> List[Dict[str, Any]]:
    """Format attribution results for table display.

    Args:
        results: List of AttributionResult objects

    Returns:
        List of dictionaries for table rows
    """
    rows = []
    for result in results:
        rows.append({
            "病案号": result.case.case_id,
            "科室": result.case.department or "未知",
            "主管医生": result.case.attending_doctor or "未知",
            "延迟天数": result.delay_days,
            "归因分类": result.attribution_type.value,
            "置信度": format_confidence(result.confidence),
        })
    return rows


def format_date(date: Optional[datetime]) -> str:
    """Format date for display.

    Args:
        date: Date object

    Returns:
        Formatted date string
    """
    if date is None:
        return "未填写"
    if isinstance(date, datetime):
        return date.strftime("%Y-%m-%d")
    return str(date)


def format_severity(severity: str) -> str:
    """Format severity level for display.

    Args:
        severity: Severity string

    Returns:
        Formatted severity with indicator
    """
    indicators = {
        "mild": "轻度",
        "moderate": "中度",
        "severe": "重度",
    }
    return indicators.get(severity, severity)


def format_confidence(confidence: float) -> str:
    """Format confidence score for display.

    Args:
        confidence: Confidence value 0.0 to 1.0

    Returns:
        Formatted percentage string
    """
    return f"{confidence * 100:.0f}%"


def format_statistics(stats: Dict[str, Any]) -> List[Dict[str, str]]:
    """Format statistics for display.

    Args:
        stats: Statistics dictionary

    Returns:
        List of key-value pairs
    """
    rows = []
    if "total_delayed" in stats:
        rows.append({"指标": "延迟病例总数", "值": str(stats["total_delayed"])})
    if "avg_delay_days" in stats:
        rows.append({"指标": "平均延迟天数", "值": f"{stats['avg_delay_days']:.1f}天"})
    if "max_delay_days" in stats:
        rows.append({"指标": "最长延迟天数", "值": f"{stats['max_delay_days']}天"})
    if "min_delay_days" in stats:
        rows.append({"指标": "最短延迟天数", "值": f"{stats['min_delay_days']}天"})
    if "by_severity" in stats:
        for severity, count in stats["by_severity"].items():
            rows.append({"指标": f"{format_severity(severity)}延迟", "值": str(count)})
    if "by_department" in stats:
        for dept, count in sorted(stats["by_department"].items(), key=lambda x: x[1], reverse=True):
            rows.append({"指标": f"科室: {dept}", "值": str(count)})
    return rows


def format_import_summary(stats: Dict[str, int]) -> str:
    """Format import statistics summary.

    Args:
        stats: Import statistics dictionary

    Returns:
        Formatted summary string
    """
    total = stats.get("total", 0)
    success = stats.get("success", 0)
    failed = stats.get("failed", 0)
    rate = (success / max(1, total) * 100) if total > 0 else 0

    return f"导入总计: {total} 条, 成功: {success} 条, 失败: {failed} 条, 成功率: {rate:.1f}%"


def format_delay_summary(delay_count: int, total_count: int, threshold: int) -> str:
    """Format delay detection summary.

    Args:
        delay_count: Number of delayed cases
        total_count: Total number of cases
        threshold: Delay threshold in days

    Returns:
        Formatted summary string
    """
    rate = (delay_count / max(1, total_count) * 100) if total_count > 0 else 0
    return (
        f"共检测 {total_count} 例, 发现延迟病例 {delay_count} 例 "
        f"(阈值: {threshold}天, 延迟率: {rate:.1f}%)"
    )
