"""
Check report timestamp fetcher for attribution analysis.
"""
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.attribution.date_utils import parse_check_date
from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class CheckReport:
    """Represents a check report with timestamp."""
    case_id: str
    report_type: str  # CT, MRI, X-ray, Lab, etc.
    report_date: Optional[datetime]
    report_description: str = ""

    def is_after(self, other_date: datetime) -> bool:
        """Check if report date is after another date."""
        if self.report_date is None:
            return False
        return self.report_date > other_date


class ReportFetcher:
    """Fetches check report timestamps from various sources."""

    def __init__(self):
        """Initialize report fetcher."""
        self._report_cache: Dict[str, List[CheckReport]] = {}

    def fetch_from_csv(
        self,
        csv_path: str,
        case_id_col: str = "病案号",
        report_type_col: str = "报告类型",
        date_col: str = "报告日期",
        encoding: str = "utf-8-sig"
    ) -> Dict[str, List[CheckReport]]:
        """Fetch check reports from CSV file.

        Args:
            csv_path: Path to CSV file
            case_id_col: Column name for case ID
            report_type_col: Column name for report type
            date_col: Column name for report date
            encoding: File encoding

        Returns:
            Dict mapping case_id -> list of CheckReport
        """
        import csv

        reports: Dict[str, List[CheckReport]] = {}
        path = Path(csv_path)

        if not path.exists():
            logger.warning(f"Report CSV not found: {csv_path}")
            return reports

        try:
            with open(path, "r", encoding=encoding) as f:
                reader = csv.DictReader(f)
                for row_num, row in enumerate(reader, start=2):
                    case_id = row.get(case_id_col, "").strip()
                    if not case_id:
                        continue

                    report_type = row.get(report_type_col, "未知").strip()
                    date_str = row.get(date_col, "").strip()
                    report_date = parse_check_date(date_str)

                    report = CheckReport(
                        case_id=case_id,
                        report_type=report_type,
                        report_date=report_date,
                        report_description=row.get("报告描述", ""),
                    )

                    if case_id not in reports:
                        reports[case_id] = []
                    reports[case_id].append(report)

            logger.info(f"Fetched {sum(len(r) for r in reports.values())} reports from CSV")

        except Exception as e:
            logger.error(f"Error reading report CSV: {e}")

        return reports

    def fetch_from_excel(
        self,
        excel_path: str,
        case_id_col: str = "病案号",
        report_type_col: str = "报告类型",
        date_col: str = "报告日期",
        sheet_name: Optional[str] = None
    ) -> Dict[str, List[CheckReport]]:
        """Fetch check reports from Excel file.

        Args:
            excel_path: Path to Excel file
            case_id_col: Column name for case ID
            report_type_col: Column name for report type
            date_col: Column name for report date
            sheet_name: Sheet name to read (first sheet if None)

        Returns:
            Dict mapping case_id -> list of CheckReport
        """
        try:
            import openpyxl
        except ImportError:
            logger.error("openpyxl not installed, cannot read Excel files")
            return {}

        reports: Dict[str, List[CheckReport]] = {}
        path = Path(excel_path)

        if not path.exists():
            logger.warning(f"Report Excel not found: {excel_path}")
            return reports

        try:
            wb = openpyxl.load_workbook(path, data_only=True)
            ws = wb[sheet_name] if sheet_name else wb.active

            # Get headers from first row
            headers = [cell.value for cell in ws[1]]
            case_id_idx = self._find_column(headers, case_id_col)
            report_type_idx = self._find_column(headers, report_type_col)
            date_idx = self._find_column(headers, date_col)

            if case_id_idx is None:
                logger.error(f"Case ID column '{case_id_col}' not found in Excel")
                return reports

            for row in ws.iter_rows(min_row=2, values_only=True):
                case_id = str(row[case_id_idx] or "").strip()
                if not case_id:
                    continue

                report_type = ""
                if report_type_idx is not None:
                    report_type = str(row[report_type_idx] or "未知").strip()

                date_str = ""
                if date_idx is not None:
                    date_str = str(row[date_idx] or "").strip()

                report_date = parse_check_date(date_str)

                report = CheckReport(
                    case_id=case_id,
                    report_type=report_type,
                    report_date=report_date,
                )

                if case_id not in reports:
                    reports[case_id] = []
                reports[case_id].append(report)

            logger.info(f"Fetched {sum(len(r) for r in reports.values())} reports from Excel")

        except Exception as e:
            logger.error(f"Error reading report Excel: {e}")

        return reports

    def get_context_for_case(
        self,
        case_id: str,
        reports: Dict[str, List[CheckReport]]
    ) -> Dict[str, Any]:
        """Get attribution context for a specific case.

        Args:
            case_id: Case ID to look up
            reports: Dict of case_id -> reports

        Returns:
            Context dict with check_report_dates
        """
        case_reports = reports.get(case_id, [])
        check_dates = [
            r.report_date.isoformat() if r.report_date else None
            for r in case_reports
        ]
        check_dates = [d for d in check_dates if d is not None]

        return {
            "check_report_dates": check_dates,
            "report_count": len(case_reports),
            "report_types": list(set(r.report_type for r in case_reports)),
        }

    def get_context_for_all(
        self, reports: Dict[str, List[CheckReport]]
    ) -> Dict[str, Dict[str, Any]]:
        """Get attribution context for all cases.

        Args:
            reports: Dict of case_id -> reports

        Returns:
            Dict of case_id -> context dict
        """
        return {
            case_id: self.get_context_for_case(case_id, reports)
            for case_id in reports
        }

    @staticmethod
    def _find_column(headers: List[str], target: str) -> Optional[int]:
        """Find column index by name (case-insensitive).

        Args:
            headers: List of header names
            target: Target column name

        Returns:
            Column index or None if not found
        """
        target_lower = target.lower()
        for i, header in enumerate(headers):
            if header and header.lower() == target_lower:
                return i
        return None
