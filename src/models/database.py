"""
SQLite 数据库连接和表创建
"""
import sqlite3
from pathlib import Path
from typing import Optional

from .case_record import CaseRecord


class Database:
    """SQLite 数据库管理"""

    def __init__(self, db_path: str = "data/diagnosis_delay.db"):
        self.db_path = db_path
        self._ensure_db_dir()
        self._init_db()

    def _ensure_db_dir(self):
        """确保数据库目录存在"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

    def _init_db(self):
        """初始化数据库表结构"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS case_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id TEXT NOT NULL UNIQUE,
                admission_date TEXT NOT NULL,
                diagnosis_date TEXT,
                discharge_date TEXT NOT NULL,
                discharge_diagnosis TEXT,
                department TEXT,
                attending_doctor TEXT,
                admission_days INTEGER DEFAULT 0,
                delay_days INTEGER DEFAULT 0,
                is_delayed INTEGER DEFAULT 0,
                attribution TEXT
            )
        """)
        conn.commit()
        conn.close()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        return sqlite3.connect(self.db_path)

    def insert_case(self, case: CaseRecord) -> bool:
        """插入病案记录"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO case_records
                (case_id, admission_date, diagnosis_date, discharge_date,
                 discharge_diagnosis, department, attending_doctor,
                 admission_days, delay_days, is_delayed, attribution)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                case.case_id,
                case.admission_date.isoformat() if case.admission_date else None,
                case.diagnosis_date.isoformat() if case.diagnosis_date else None,
                case.discharge_date.isoformat() if case.discharge_date else None,
                case.discharge_diagnosis,
                case.department,
                case.attending_doctor,
                case.admission_days,
                case.delay_days,
                1 if case.is_delayed else 0,
                case.attribution
            ))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False

    def get_all_cases(self):
        """获取所有病案记录"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM case_records")
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_delayed_cases(self, min_days: int = 0):
        """获取延迟病例"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM case_records WHERE is_delayed = 1 AND delay_days >= ?",
            (min_days,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_cases_by_department(self, department: str):
        """按科室筛选病例"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM case_records WHERE department = ?",
            (department,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_cases_by_doctor(self, doctor: str):
        """按医生筛选病例"""
        conn = self._get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM case_records WHERE attending_doctor = ?",
            (doctor,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_statistics(self):
        """获取统计信息"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                COUNT(*) as total,
                SUM(is_delayed) as delayed_count,
                AVG(CASE WHEN is_delayed THEN delay_days ELSE NULL END) as avg_delay
            FROM case_records
        """)
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else {}

    def delete_all(self):
        """清空所有记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM case_records")
        conn.commit()
        conn.close()