"""
CaseRecord 数据模型 - 病案记录
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class CaseRecord:
    """病案记录数据模型"""
    case_id: str                    # 病案号
    admission_date: date            # 入院日期
    diagnosis_date: Optional[date]  # 确诊日期
    discharge_date: date            # 出院日期
    discharge_diagnosis: str       # 出院诊断
    department: str                 # 科室
    attending_doctor: str           # 主管医生
    admission_days: int             # 住院天数
    delay_days: int = 0             # 延迟天数
    is_delayed: bool = False       # 延迟标记
    attribution: Optional[str] = None  # 归因分类

    def __post_init__(self):
        if self.admission_date and self.diagnosis_date:
            delta = self.diagnosis_date - self.admission_date
            self.admission_days = delta.days