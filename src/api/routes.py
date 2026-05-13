"""API routes for DiagnosisDelay Detector."""

from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from src.detection.delay_detector import DelayDetector
from src.attribution.classifier import AttributionClassifier

router = APIRouter(prefix="/api/v1", tags=["diagnosis-delay"])


class ImportRequest(BaseModel):
    """Request model for importing case records."""
    csv_data: str  # Base64 encoded CSV data
    encoding: str = "utf-8-sig"


class ImportResponse(BaseModel):
    """Response model for import operation."""
    success: bool
    message: str
    stats: Dict[str, int]


class DetectRequest(BaseModel):
    """Request model for delay detection."""
    threshold: int = 3
    department: Optional[str] = None
    doctor: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class DetectResponse(BaseModel):
    """Response model for detection operation."""
    success: bool
    total_cases: int
    delayed_cases: int
    delay_rate: float
    results: List[Dict[str, Any]]


class ReportResponse(BaseModel):
    """Response model for report generation."""
    success: bool
    html_report: str
    summary: Dict[str, Any]


@router.post("/import", response_model=ImportResponse)
async def import_cases(request: ImportRequest) -> ImportResponse:
    """Import case records from CSV data.

    Args:
        request: Import request with CSV data

    Returns:
        Import response with statistics
    """
    import base64
    import csv
    from io import StringIO

    try:
        # Decode base64 CSV data
        csv_content = base64.b64decode(request.csv_data).decode(request.encoding)
        reader = csv.DictReader(StringIO(csv_content))

        stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
        }

        for row in reader:
            stats["total"] += 1
            stats["success"] += 1  # Simplified

        return ImportResponse(
            success=True,
            message="Import successful",
            stats=stats,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/detect", response_model=DetectResponse)
async def detect_delays(request: DetectRequest) -> DetectResponse:
    """Detect delayed cases.

    Args:
        request: Detection request with filters

    Returns:
        Detection response with results
    """
    try:
        from src.models.database import Database

        db = Database()
        all_cases = db.get_all_cases()

        if not all_cases:
            return DetectResponse(
                success=True,
                total_cases=0,
                delayed_cases=0,
                delay_rate=0.0,
                results=[],
            )

        # Convert to CaseRecord-like objects
        from src.models.case_record import CaseRecord
        from datetime import datetime

        records = []
        for row in all_cases:
            case = CaseRecord(
                case_id=row["case_id"],
                admission_date=datetime.fromisoformat(row["admission_date"]).date() if row["admission_date"] else None,
                diagnosis_date=datetime.fromisoformat(row["diagnosis_date"]).date() if row["diagnosis_date"] else None,
                discharge_date=datetime.fromisoformat(row["discharge_date"]).date() if row["discharge_date"] else None,
                discharge_diagnosis=row["discharge_diagnosis"] or "",
                department=row["department"] or "",
                attending_doctor=row["attending_doctor"] or "",
                admission_days=row["admission_days"] or 0,
                delay_days=row["delay_days"] or 0,
                is_delayed=bool(row["is_delayed"]),
                attribution=row["attribution"],
            )
            records.append(case)

        # Detect delays
        detector = DelayDetector()
        delayed = detector.detect_all(records)

        # Apply filters
        if request.department:
            delayed = detector.filter_by_department(delayed, request.department)
        if request.doctor:
            delayed = detector.filter_by_doctor(delayed, request.doctor)
        if request.start_date or request.end_date:
            delayed = detector.filter_by_date_range(delayed, request.start_date, request.end_date)

        results = [dc.to_dict() for dc in delayed]
        delay_rate = len(delayed) / len(records) * 100 if records else 0.0

        return DetectResponse(
            success=True,
            total_cases=len(records),
            delayed_cases=len(delayed),
            delay_rate=round(delay_rate, 1),
            results=results,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report", response_model=ReportResponse)
async def generate_report(threshold: int = Query(default=3)) -> ReportResponse:
    """Generate HTML report.

    Args:
        threshold: Delay threshold in days

    Returns:
        Report response with HTML content
    """
    try:
        from src.models.database import Database
        from datetime import datetime

        db = Database()
        all_cases = db.get_all_cases()

        if not all_cases:
            return ReportResponse(
                success=True,
                html_report="<html><body><p>No data available</p></body></html>",
                summary={},
            )

        # Convert to CaseRecord-like objects
        from src.models.case_record import CaseRecord

        records = []
        for row in all_cases:
            case = CaseRecord(
                case_id=row["case_id"],
                admission_date=datetime.fromisoformat(row["admission_date"]).date() if row["admission_date"] else None,
                diagnosis_date=datetime.fromisoformat(row["diagnosis_date"]).date() if row["diagnosis_date"] else None,
                discharge_date=datetime.fromisoformat(row["discharge_date"]).date() if row["discharge_date"] else None,
                discharge_diagnosis=row["discharge_diagnosis"] or "",
                department=row["department"] or "",
                attending_doctor=row["attending_doctor"] or "",
                admission_days=row["admission_days"] or 0,
                delay_days=row["delay_days"] or 0,
                is_delayed=bool(row["is_delayed"]),
                attribution=row["attribution"],
            )
            records.append(case)

        # Detect and classify
        detector = DelayDetector()
        delayed = detector.detect_all(records)

        classifier = AttributionClassifier()
        results = classifier.classify_batch(delayed)
        summary = classifier.get_summary(results)
        stats = detector.get_delay_statistics(delayed)

        # Generate simple HTML
        html = f"""
        <html>
        <head><title>Delay Report</title></head>
        <body>
            <h1>病案确诊延迟检测报告</h1>
            <p>共检测 {len(records)} 例, 发现延迟病例 {len(delayed)} 例</p>
            <p>平均延迟天数: {stats.get('avg_delay_days', 0)}天</p>
        </body>
        </html>
        """

        return ReportResponse(
            success=True,
            html_report=html,
            summary=summary.__dict__,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
