"""Sample data generator for testing and demonstration."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import List


# Sample departments
DEPARTMENTS = [
    "心内科", "呼吸内科", "消化内科", "神经内科", "肾内科",
    "内分泌科", "血液科", "风湿免疫科", "感染科", "急诊科",
    "普外科", "骨科", "神经外科", "泌尿外科", "胸外科",
    "心外科", "妇科", "产科", "儿科", "眼科", "耳鼻喉科",
    "口腔科", "皮肤科", "肿瘤科", "康复科",
]

# Sample doctors
DOCTORS = [
    "张伟", "王芳", "李明", "刘洋", "陈静",
    "杨帆", "赵强", "周敏", "吴涛", "郑红",
    "孙杰", "马丽", "朱鹏", "胡军", "郭霞",
    "林峰", "黄丽", "徐涛", "何敏", "高建",
]

# Sample diagnoses (with some complex ones)
DIAGNOSES_NORMAL = [
    "急性上呼吸道感染",
    "社区获得性肺炎",
    "急性胃肠炎",
    "泌尿道感染",
    "高血压病2级",
    "2型糖尿病",
    "冠心病稳定型心绞痛",
    "颈椎病",
    "腰椎间盘突出症",
    "类风湿性关节炎",
    "带状疱疹",
    "过敏性皮炎",
    "急性支气管炎",
    "慢性胃炎",
    "胆囊结石",
]

DIAGNOSES_COMPLEX = [
    "多发性骨髓瘤待排",
    "肺部阴影待查：肺癌？结核？",
    "腹痛查因：急性阑尾炎？胃肠炎？",
    "发热原因待查：感染？自身免疫性疾病？",
    "贫血原因待查：血液系统疾病？营养性贫血？",
    "肝功能异常查因：病毒性肝炎？药物性肝损？",
    "胸闷待查：冠心病？肺部疾病？心理因素？",
    "意识障碍查因：脑血管意外？代谢性脑病？",
    "全身多处复合伤：颅脑损伤？胸腹部脏器损伤？",
    "危重病人抢救后：多器官功能障碍？",
]


def generate_admission_date(start_date: datetime, end_date: datetime) -> datetime:
    """Generate a random admission date.

    Args:
        start_date: Start of date range
        end_date: End of date range

    Returns:
        Random datetime in range
    """
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    return start_date + timedelta(days=random_days)


def generate_delay_days(severity: str) -> int:
    """Generate delay days based on severity.

    Args:
        severity: "none", "mild", "moderate", or "severe"

    Returns:
        Number of delay days
    """
    if severity == "none":
        return random.randint(0, 2)
    elif severity == "mild":
        return random.randint(3, 4)
    elif severity == "moderate":
        return random.randint(5, 7)
    else:
        return random.randint(8, 20)


def generate_case_record(case_num: int, admission_date: datetime, is_delayed: bool, diagnosis_type: str) -> dict:
    """Generate a single case record.

    Args:
        case_num: Case number for ID
        admission_date: Admission date
        is_delayed: Whether case should be delayed
        diagnosis_type: "normal", "complex", or "mixed"

    Returns:
        Dictionary with case data
    """
    case_id = f"2026{case_num:06d}"

    # Hospital stay is typically 3-14 days
    hospital_days = random.randint(3, 14)
    discharge_date = admission_date + timedelta(days=hospital_days)

    # Generate delay
    if is_delayed:
        delay_days = generate_delay_days(random.choice(["mild", "moderate", "severe"]))
    else:
        delay_days = generate_delay_days("none")

    # Calculate diagnosis date
    diagnosis_date = admission_date + timedelta(days=delay_days) if delay_days > 0 else admission_date

    # Select diagnosis based on type
    if diagnosis_type == "complex":
        diagnosis = random.choice(DIAGNOSES_COMPLEX)
    elif diagnosis_type == "normal":
        diagnosis = random.choice(DIAGNOSES_NORMAL)
    else:
        diagnosis = random.choice(DIAGNOSES_NORMAL + DIAGNOSES_COMPLEX)

    # Select department and doctor
    department = random.choice(DEPARTMENTS)
    doctor = random.choice(DOCTORS)

    return {
        "病案号": case_id,
        "入院日期": admission_date.strftime("%Y-%m-%d"),
        "确诊日期": diagnosis_date.strftime("%Y-%m-%d"),
        "出院日期": discharge_date.strftime("%Y-%m-%d"),
        "出院诊断": diagnosis,
        "科室": department,
        "主管医生": doctor,
        "住院天数": hospital_days,
        "延迟天数": delay_days,
        "延迟标记": "是" if delay_days > 3 else "否",
        "归因分类": "",
    }


def generate_sample_data(
    output_path: str = "data/sample_cases.csv",
    total_cases: int = 100,
    delayed_ratio: float = 0.3,
    complex_ratio: float = 0.2
) -> str:
    """Generate sample case data.

    Args:
        output_path: Output CSV path
        total_cases: Total number of cases to generate
        delayed_ratio: Ratio of delayed cases (0.0 to 1.0)
        complex_ratio: Ratio of complex diagnoses (0.0 to 1.0)

    Returns:
        Path to generated file
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    # Date range: last 6 months
    end_date = datetime.now()
    start_date = end_date - timedelta(days=180)

    records = []

    for i in range(total_cases):
        # Determine if delayed
        is_delayed = random.random() < delayed_ratio

        # Determine diagnosis type
        if random.random() < complex_ratio:
            diagnosis_type = "complex"
        else:
            diagnosis_type = "normal"

        # Generate admission date
        admission_date = generate_admission_date(start_date, end_date)

        # Generate record
        record = generate_case_record(i + 1, admission_date, is_delayed, diagnosis_type)
        records.append(record)

    # Write CSV
    fieldnames = [
        "病案号", "入院日期", "确诊日期", "出院日期", "出院诊断",
        "科室", "主管医生", "住院天数", "延迟天数", "延迟标记", "归因分类"
    ]

    with open(output, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record)

    print(f"Generated {total_cases} sample cases to {output}")
    return str(output)


if __name__ == "__main__":
    import sys

    # Get project root (parent of scripts dir)
    project_root = Path(__file__).parent.parent
    output_path = project_root / "data" / "sample_cases.csv"

    # Generate with defaults
    total = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    generate_sample_data(str(output_path), total_cases=total)
