"""Main CLI entry point for DiagnosisDelay Detector."""

import sys
import argparse
from pathlib import Path

from src.cli.commands import import_command, detect_command, report_command
from src.utils.logger import setup_logging


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser.

    Returns:
        ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="病案确诊延迟自动检测与归因器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # import command
    import_parser = subparsers.add_parser("import", help="导入病案CSV数据")
    import_parser.add_argument("csv_file", help="CSV文件路径")
    import_parser.add_argument("--db", default="data/diagnosis_delay.db", help="数据库路径")
    import_parser.add_argument("--encoding", default="utf-8-sig", help="CSV编码")

    # detect command
    detect_parser = subparsers.add_parser("detect", help="检测延迟病例")
    detect_parser.add_argument("--db", default="data/diagnosis_delay.db", help="数据库路径")
    detect_parser.add_argument("--threshold", type=int, default=3, help="延迟阈值(天)")
    detect_parser.add_argument("--department", help="按科室筛选")
    detect_parser.add_argument("--doctor", help="按医生筛选")
    detect_parser.add_argument("--output", "-o", help="导出CSV路径")

    # report command
    report_parser = subparsers.add_parser("report", help="生成HTML报告")
    report_parser.add_argument("--db", default="data/diagnosis_delay.db", help="数据库路径")
    report_parser.add_argument("--output", "-o", default="data/delay_report.html", help="输出HTML路径")
    report_parser.add_argument("--threshold", type=int, default=3, help="延迟阈值(天)")

    return parser


def main() -> int:
    """Main entry point.

    Returns:
        Exit code
    """
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    setup_logging(log_level="INFO")

    if args.command == "import":
        return import_command(args.csv_file, args.db, args.encoding)
    elif args.command == "detect":
        return detect_command(
            db_path=args.db,
            threshold=args.threshold,
            department=args.department,
            doctor=args.doctor,
            output=args.output,
        )
    elif args.command == "report":
        return report_command(
            db_path=args.db,
            output=args.output,
            threshold=args.threshold,
        )
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
