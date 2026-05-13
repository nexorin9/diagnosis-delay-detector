"""Data validation for case records."""

from typing import List, Optional

from src.models.case_record import CaseRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ValidationError(Exception):
    """Validation error exception."""

    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"[{field}] {message}")


def validate_case_record(case: CaseRecord) -> None:
    """Validate a case record.

    Args:
        case: CaseRecord to validate

    Raises:
        ValidationError: If validation fails
    """
    # Validate case_id
    if not case.case_id or not case.case_id.strip():
        raise ValidationError("case_id", "病案号不能为空")

    # Validate admission_date
    if case.admission_date is None:
        raise ValidationError("admission_date", "入院日期不能为空")

    # Validate department
    if not case.department or not case.department.strip():
        raise ValidationError("department", "科室不能为空")

    # Cross-field validation
    if case.diagnosis_date is not None and case.admission_date is not None:
        if case.diagnosis_date < case.admission_date:
            raise ValidationError(
                "diagnosis_date",
                f"确诊日期 ({case.diagnosis_date}) 早于入院日期 ({case.admission_date})"
            )

    if case.discharge_date is not None and case.admission_date is not None:
        if case.discharge_date < case.admission_date:
            raise ValidationError(
                "discharge_date",
                f"出院日期 ({case.discharge_date}) 早于入院日期 ({case.admission_date})"
            )

    if case.diagnosis_date is not None and case.discharge_date is not None:
        if case.diagnosis_date > case.discharge_date:
            raise ValidationError(
                "diagnosis_date",
                f"确诊日期 ({case.diagnosis_date}) 晚于出院日期 ({case.discharge_date})"
            )


def validate_batch(records: List[CaseRecord], stop_on_error: bool = False) -> List[ValidationError]:
    """Validate a batch of case records.

    Args:
        records: List of CaseRecord to validate
        stop_on_error: If True, stop at first error

    Returns:
        List of validation errors
    """
    errors = []
    for i, case in enumerate(records):
        try:
            validate_case_record(case)
        except ValidationError as e:
            errors.append(e)
            if stop_on_error:
                break

    return errors
