# Diagnosis Delay Detector - Automated Detection and Attribution of Diagnosis Delays in Medical Records

Import medical record front-page CSV files (admission date, diagnosis date, discharge diagnosis, department, physician, etc.), automatically detect cases with diagnosis delays, categorize them into three attribution types (waiting for examination / complex condition / physician negligence), and output delay lists and attribution reports. Designed for medical record rooms, quality control departments, and medical affairs offices.

## Features

- **CSV Import**: Supports batch import of medical record front-page CSV files with automatic date field parsing
- **Delay Detection**: Configurable delay threshold (default: 3 days), supports filtering by department/physician/time range
- **Attribution Classification**: Automatically categorizes delayed cases into three types: waiting for examination / complex condition / physician negligence
- **Visual Reports**: Generates HTML reports with statistical charts and case details
- **CLI Interaction**: Rich CLI interface with interactive operations and progress display
- **REST API**: Optional FastAPI web service providing API endpoints

## Tech Stack

- Python 3.10+
- SQLite (data storage)
- Rich CLI (interactive interface)
- Jinja2 (report templating)
- FastAPI (optional web service)

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Prepare Data

Place medical record front-page CSV files into the `data/` directory. The CSV should contain the following fields:
- Medical record number
- Admission date
- Diagnosis date
- Discharge date
- Discharge diagnosis
- Department
- Attending physician

### Basic Usage

```bash
# Import medical record data
python diagnosis-delay-detector.py import data/sample_cases.csv

# Detect delayed cases
python diagnosis-delay-detector.py detect --threshold 3

# Generate report
python diagnosis-delay-detector.py report --output report.html
```

## Configuration

Configuration file is located at `src/config/defaults.yaml`. The following parameters can be modified:
- `delay_threshold_days`: Delay threshold (default: 3 days)
- `attribution_rules`: Attribution rules configuration
- `output_path`: Output path

## Project Structure

```
diagnosis-delay-detector/
├── README.md
├── requirements.txt
├── diagnosis-delay-detector.py    # Project entry point
├── src/
│   ├── models/       # Data models
│   ├── importers/     # CSV import
│   ├── detection/     # Delay detection
│   ├── attribution/   # Attribution classification
│   ├── analytics/     # Statistical aggregation
│   ├── visualization/ # Visualization charts
│   ├── cli/           # CLI commands
│   └── api/           # REST API
├── templates/         # Jinja2 templates
├── data/              # Data directory
└── tests/             # Unit tests
```

## Usage Examples

### Import Data

```bash
$ python diagnosis-delay-detector.py import data/sample_cases.csv
Importing medical record data...
[100%] Import complete: 500 records
Success: 498 | Failed: 2
```

### Detect Delays

```bash
$ python diagnosis-delay-detector.py detect --threshold 3 --dept Internal Medicine
Detected delayed cases: 23
+------------------+----------+--------+------+
| Record No.       | Dept     | Delay  | Attribution |
+------------------+----------+--------+------+
| 2025001234       | Internal | 5      | Exam Wait  |
| 2025001567       | Internal | 7      | Negligence |
...
```

### Generate Report

```bash
$ python diagnosis-delay-detector.py report --output delay_report.html
Report generated: delay_report.html
```

## Development

```bash
# Run tests
pytest tests/

# Code quality checks
ruff check src/
mypy src/
```

## License

MIT License
