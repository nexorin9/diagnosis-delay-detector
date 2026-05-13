"""CSV importer module for case record data."""

import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from src.importers.date_parser import parse_date
from src.importers.validation import validate_case_record
from src.models.case_record import CaseRecord
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CSVImporter:
    """Import case records from CSV file."""

    # Standard field mapping: CSV column name -> CaseRecord field
    FIELD_MAPPING = {
        "病案号": "case_id",
        "入院日期": "admission_date",
        "确诊日期": "diagnosis_date",
        "出院日期": "discharge_date",
        "出院诊断": "discharge_diagnosis",
        "科室": "department",
        "主管医生": "attending_doctor",
        "住院天数": "admission_days",
        "延迟天数": "delay_days",
        "延迟标记": "is_delayed",
        "归因分类": "attribution",
    }

    # Alternative field names (for compatibility with different CSV formats)
    FIELD_ALIASES = {
        "case_id": ["病案号", "病案ID", "病案编号", "编号"],
        "admission_date": ["入院日期", "入院时间", "入院 Date"],
        "diagnosis_date": ["确诊日期", "确诊时间", "确诊 Date"],
        "discharge_date": ["出院日期", "出院时间", "出院 Date"],
        "diagnosis": ["出院诊断", "诊断", "主要诊断", "出院诊断"],
        "department": ["科室", "所在科室", "科室名称"],
        "attending_doctor": ["主管医生", "主治医生", "主治医师", "主管医师"],
        "hospital_days": ["住院天数", "住院日", "住院天数"],
        "delay_days": ["延迟天数", "延迟日"],
        "is_delayed": ["延迟标记", "是否延迟", "延迟"],
        "attribution": ["归因分类", "归因", "延迟原因"],
    }

    def __init__(self, file_path: str, encoding: str = "utf-8-sig"):
        """Initialize CSV importer.

        Args:
            file_path: Path to CSV file
            encoding: File encoding (default: utf-8-sig for Excel exported CSV)
        """
        self.file_path = Path(file_path)
        self.encoding = encoding
        self.field_mapping: Dict[str, str] = {}
        self.headers: List[str] = []
        self.stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0,
        }
        self.errors: List[Tuple[int, str]] = []

    def detect_field_mapping(self, headers: List[str]) -> Dict[str, str]:
        """Auto-detect field mapping from CSV headers.

        Args:
            headers: List of CSV column headers

        Returns:
            Mapping from standard field name to CSV column index
        """
        mapping = {}
        headers_lower = [h.strip().lower() for h in headers]

        # First try exact mapping
        for standard_name, csv_names in self.FIELD_ALIASES.items():
            for i, header in enumerate(headers):
                if header.strip() in csv_names or header.strip().lower() in [n.lower() for n in csv_names]:
                    mapping[standard_name] = i
                    break

        logger.debug(f"Detected field mapping: {mapping}")
        return mapping

    def read_csv(self) -> List[Dict[str, str]]:
        """Read CSV file and return raw rows.

        Returns:
            List of row dictionaries
        """
        rows = []
        with open(self.file_path, "r", encoding=self.encoding) as f:
            reader = csv.DictReader(f)
            self.headers = reader.fieldnames or []
            for row in reader:
                rows.append(row)
        return rows

    def parse_row(self, row: Dict[str, str], row_num: int) -> Optional[CaseRecord]:
        """Parse a single CSV row into CaseRecord.

        Args:
            row: Raw row dictionary
            row_num: Row number for error reporting

        Returns:
            CaseRecord object or None if parsing failed
        """
        try:
            # Map fields
            values = {}
            for standard_name, csv_index in self.field_mapping.items():
                col_name = self.headers[csv_index]
                values[standard_name] = row.get(col_name, "").strip()

            # Parse dates
            admission_date = parse_date(values.get("admission_date", ""))
            diagnosis_date = parse_date(values.get("diagnosis_date", ""))
            discharge_date = parse_date(values.get("discharge_date", ""))

            if admission_date is None:
                raise ValueError(f"无法解析入院日期: {values.get('admission_date')}")

            # Create CaseRecord
            case = CaseRecord(
                case_id=values.get("case_id", ""),
                admission_date=admission_date,
                diagnosis_date=diagnosis_date,
                discharge_date=discharge_date,
                discharge_diagnosis=values.get("discharge_diagnosis", ""),
                department=values.get("department", ""),
                attending_doctor=values.get("attending_doctor", ""),
                admission_days=int(values.get("admission_days", 0)) if values.get("admission_days") else 0,
                delay_days=int(values.get("delay_days", 0)) if values.get("delay_days") else 0,
                is_delayed=values.get("is_delayed", "否") in ("是", "是", "1", "True", "true"),
                attribution=values.get("attribution", ""),
            )

            # Validate
            validate_case_record(case)

            return case

        except Exception as e:
            logger.warning(f"Row {row_num} 解析失败: {e}")
            self.errors.append((row_num, str(e)))
            return None

    def import_all(self) -> Tuple[List[CaseRecord], Dict[str, int]]:
        """Import all case records from CSV.

        Returns:
            Tuple of (list of CaseRecord, statistics dict)
        """
        rows = self.read_csv()
        self.stats["total"] = len(rows)

        # Auto-detect field mapping
        self.field_mapping = self.detect_field_mapping(self.headers)

        if not self.field_mapping:
            raise ValueError("无法识别 CSV 列头，请检查文件格式")

        records = []
        for i, row in enumerate(rows, start=2):  # Start at 2 (1-indexed + header row)
            case = self.parse_row(row, i)
            if case is not None:
                records.append(case)
                self.stats["success"] += 1
            else:
                self.stats["failed"] += 1

        return records, self.stats

    def get_import_report(self) -> str:
        """Generate import report.

        Returns:
            Formatted import report string
        """
        report_lines = [
            "=" * 50,
            "CSV 导入报告",
            "=" * 50,
            f"文件: {self.file_path}",
            f"总行数: {self.stats['total']}",
            f"成功: {self.stats['success']}",
            f"失败: {self.stats['failed']}",
            f"跳过: {self.stats['skipped']}",
            f"成功率: {self.stats['success'] / max(1, self.stats['total']) * 100:.1f}%",
        ]

        if self.errors:
            report_lines.append("")
            report_lines.append("错误详情:")
            for row_num, error in self.errors[:10]:  # Show first 10 errors
                report_lines.append(f"  Row {row_num}: {error}")
            if len(self.errors) > 10:
                report_lines.append(f"  ... 还有 {len(self.errors) - 10} 个错误")

        return "\n".join(report_lines)


def import_csv(file_path: str, encoding: str = "utf-8-sig") -> Tuple[List[CaseRecord], Dict[str, int]]:
    """Convenience function to import CSV file.

    Args:
        file_path: Path to CSV file
        encoding: File encoding

    Returns:
        Tuple of (list of CaseRecord, statistics dict)
    """
    importer = CSVImporter(file_path, encoding)
    return importer.import_all()