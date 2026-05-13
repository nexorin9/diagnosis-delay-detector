"""CLI commands implementation."""

import sys
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.table import Table

from src.cli.formatters import (
    format_delay_case_table,
    format_attribution_table,
    format_statistics,
    format_import_summary,
    format_delay_summary,
)
from src.importers.csv_importer import CSVImporter
from src.models.database import Database
from src.detection.delay_detector import DelayDetector
from src.attribution.classifier import AttributionClassifier
from src.utils.logger import get_logger, setup_logging

console = Console()
logger = get_logger(__name__)


def import_command(csv_path: str, db_path: str = "data/diagnosis_delay.db", encoding: str = "utf-8-sig") -> int:
    """Import case records from CSV.

    Args:
        csv_path: Path to CSV file
        db_path: Path to SQLite database
        encoding: CSV file encoding

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    setup_logging(log_level="INFO")
    console.print("[bold blue]正在导入病案数据...[/bold blue]")

    csv_file = Path(csv_path)
    if not csv_file.exists():
        console.print(f"[bold red]错误: 文件不存在: {csv_path}[/bold red]")
        return 1

    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("读取CSV...", total=None)

            importer = CSVImporter(csv_path, encoding=encoding)
            records, stats = importer.import_all()

            progress.update(task, completed=True)

        if not records:
            console.print("[bold yellow]警告: 未导入任何记录[/bold yellow]")
            return 1

        # Save to database
        db = Database(db_path)
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("保存到数据库...", total=len(records))
            for record in records:
                db.insert_case(record)
                progress.advance(task)

        console.print(f"[bold green]导入成功![/bold green]")
        console.print(format_import_summary(stats))

        return 0

    except Exception as e:
        console.print(f"[bold red]导入失败: {e}[/bold red]")
        logger.error(f"Import error: {e}", exc_info=True)
        return 1


def detect_command(
    db_path: str = "data/diagnosis_delay.db",
    threshold: int = 3,
    department: Optional[str] = None,
    doctor: Optional[str] = None,
    output: Optional[str] = None,
) -> int:
    """Detect delayed cases from database.

    Args:
        db_path: Path to SQLite database
        threshold: Delay threshold in days
        department: Filter by department
        doctor: Filter by doctor
        output: Output file path (CSV)

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    setup_logging(log_level="INFO")
    console.print("[bold blue]正在检测延迟病例...[/bold blue]")

    try:
        db = Database(db_path)
        all_cases = db.get_all_cases()

        if not all_cases:
            console.print("[bold yellow]数据库中无病案记录[/bold yellow]")
            return 1

        # Convert to CaseRecord-like objects for detector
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
        if department:
            delayed = detector.filter_by_department(delayed, department)
        if doctor:
            delayed = detector.filter_by_doctor(delayed, doctor)

        console.print(format_delay_summary(len(delayed), len(records), threshold))

        if not delayed:
            console.print("[bold green]未发现延迟病例[/bold green]")
            return 0

        # Display results
        table = Table(title="延迟病例清单")
        table.add_column("病案号", style="cyan")
        table.add_column("科室", style="magenta")
        table.add_column("主管医生", style="green")
        table.add_column("入院日期", style="yellow")
        table.add_column("确诊日期", style="yellow")
        table.add_column("延迟天数", style="red", justify="right")
        table.add_column("严重程度", style="red")

        for dc in delayed:
            table.add_row(
                dc.case.case_id,
                dc.case.department or "未知",
                dc.case.attending_doctor or "未知",
                str(dc.case.admission_date) if dc.case.admission_date else "未填写",
                str(dc.case.diagnosis_date) if dc.case.diagnosis_date else "未填写",
                str(dc.delay_days),
                {"mild": "轻度", "moderate": "中度", "severe": "重度"}.get(dc.severity, dc.severity),
            )

        console.print(table)

        # Statistics
        stats = detector.get_delay_statistics(delayed)
        stats_table = Table(title="统计信息")
        stats_table.add_column("指标", style="cyan")
        stats_table.add_column("值", style="magenta")

        for row in format_statistics(stats):
            stats_table.add_row(row["指标"], row["值"])

        console.print(stats_table)

        # Export to CSV if requested
        if output:
            import csv
            with open(output, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=["病案号", "科室", "主管医生", "入院日期", "确诊日期", "延迟天数", "严重程度"])
                writer.writeheader()
                for dc in delayed:
                    writer.writerow({
                        "病案号": dc.case.case_id,
                        "科室": dc.case.department or "未知",
                        "主管医生": dc.case.attending_doctor or "未知",
                        "入院日期": str(dc.case.admission_date) if dc.case.admission_date else "未填写",
                        "确诊日期": str(dc.case.diagnosis_date) if dc.case.diagnosis_date else "未填写",
                        "延迟天数": dc.delay_days,
                        "严重程度": dc.severity,
                    })
            console.print(f"[bold green]已导出到: {output}[/bold green]")

        return 0

    except Exception as e:
        console.print(f"[bold red]检测失败: {e}[/bold red]")
        logger.error(f"Detection error: {e}", exc_info=True)
        return 1


def report_command(
    db_path: str = "data/diagnosis_delay.db",
    output: str = "data/delay_report.html",
    threshold: int = 3,
) -> int:
    """Generate HTML report.

    Args:
        db_path: Path to SQLite database
        output: Output HTML file path
        threshold: Delay threshold in days

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    setup_logging(log_level="INFO")
    console.print("[bold blue]正在生成报告...[/bold blue]")

    try:
        db = Database(db_path)
        all_cases = db.get_all_cases()

        if not all_cases:
            console.print("[bold yellow]数据库中无病案记录[/bold yellow]")
            return 1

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

        # Classify attributions
        classifier = AttributionClassifier()
        results = classifier.classify_batch(delayed)

        # Get summary
        summary = classifier.get_summary(results)
        stats = detector.get_delay_statistics(delayed)

        # Render HTML report
        from jinja2 import Environment, FileSystemLoader, select_autoescape

        template_dir = Path(__file__).parent.parent / "templates"
        if template_dir.exists():
            env = Environment(
                loader=FileSystemLoader(str(template_dir)),
                autoescape=select_autoescape(['html', 'xml'])
            )
            template = env.get_template("report.html")
        else:
            # Fallback to simple HTML
            template = None

        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if template:
            html_content = template.render(
                stats=stats,
                summary=summary,
                results=results,
                threshold=threshold,
            )
        else:
            # Simple HTML generation
            html_content = generate_simple_html(stats, summary, results, threshold)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        console.print(f"[bold green]报告已生成: {output}[/bold green]")
        return 0

    except Exception as e:
        console.print(f"[bold red]报告生成失败: {e}[/bold red]")
        logger.error(f"Report error: {e}", exc_info=True)
        return 1


def generate_simple_html(stats, summary, results, threshold):
    """Generate a simple HTML report without Jinja2 template."""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>病案确诊延迟检测报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .summary {{ background-color: #e7f3ff; padding: 15px; border-radius: 5px; }}
    </style>
</head>
<body>
    <h1>病案确诊延迟检测报告</h1>
    <div class="summary">
        <h2>统计概览</h2>
        <p>延迟病例总数: {stats.get('total_delayed', 0)}</p>
        <p>平均延迟天数: {stats.get('avg_delay_days', 0)}天</p>
        <p>最长延迟天数: {stats.get('max_delay_days', 0)}天</p>
        <p>检测阈值: {threshold}天</p>
    </div>
    <h2>延迟病例明细</h2>
    <table>
        <tr>
            <th>病案号</th>
            <th>科室</th>
            <th>主管医生</th>
            <th>延迟天数</th>
            <th>归因分类</th>
        </tr>
"""
    for r in results:
        html += f"""        <tr>
            <td>{r.case.case_id}</td>
            <td>{r.case.department or '未知'}</td>
            <td>{r.case.attending_doctor or '未知'}</td>
            <td>{r.delay_days}</td>
            <td>{r.attribution_type.value}</td>
        </tr>
"""
    html += """    </table>
</body>
</html>"""
    return html
