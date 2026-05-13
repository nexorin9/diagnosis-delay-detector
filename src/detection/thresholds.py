"""
Threshold configuration for delay detection.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import yaml

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ThresholdConfig:
    """Configuration for delay detection thresholds."""

    default_threshold: int = 3  # Days after which diagnosis is considered delayed
    mild_threshold: int = 3     # Upper bound for mild severity
    moderate_threshold: int = 7  # Upper bound for moderate severity
    # Anything above moderate_threshold is severe

    # Department-specific thresholds (department name -> threshold in days)
    department_thresholds: Optional[Dict[str, int]] = None

    # Doctor-specific thresholds (doctor name -> threshold in days)
    doctor_thresholds: Optional[Dict[str, int]] = None

    def __post_init__(self):
        if self.department_thresholds is None:
            self.department_thresholds = {}
        if self.doctor_thresholds is None:
            self.doctor_thresholds = {}

    def get_threshold_for_department(self, department: str) -> int:
        """Get delay threshold for a specific department.

        Args:
            department: Department name

        Returns:
            Threshold in days
        """
        return self.department_thresholds.get(department, self.default_threshold)

    def get_threshold_for_doctor(self, doctor: str) -> int:
        """Get delay threshold for a specific doctor.

        Args:
            doctor: Doctor name

        Returns:
            Threshold in days
        """
        return self.doctor_thresholds.get(doctor, self.default_threshold)


# Global default configuration
_default_config: Optional[ThresholdConfig] = None


def get_threshold_config() -> ThresholdConfig:
    """Get the global default threshold configuration.

    Returns:
        Default ThresholdConfig instance
    """
    global _default_config
    if _default_config is None:
        _default_config = ThresholdConfig()
    return _default_config


def load_threshold_config(config_path: str) -> ThresholdConfig:
    """Load threshold configuration from a YAML file.

    Args:
        config_path: Path to YAML configuration file

    Returns:
        Loaded ThresholdConfig
    """
    path = Path(config_path)
    if not path.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_threshold_config()

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not data:
        return get_threshold_config()

    return ThresholdConfig(
        default_threshold=data.get("default_threshold", 3),
        mild_threshold=data.get("mild_threshold", 3),
        moderate_threshold=data.get("moderate_threshold", 7),
        department_thresholds=data.get("department_thresholds", {}),
        doctor_thresholds=data.get("doctor_thresholds", {}),
    )


def set_default_config(config: ThresholdConfig) -> None:
    """Set the global default threshold configuration.

    Args:
        config: ThresholdConfig to use as default
    """
    global _default_config
    _default_config = config


# Convenience function to create a config from dict
def create_threshold_config(
    default_threshold: int = 3,
    mild_threshold: int = 3,
    moderate_threshold: int = 7,
    department_thresholds: Optional[Dict[str, int]] = None,
    doctor_thresholds: Optional[Dict[str, int]] = None,
) -> ThresholdConfig:
    """Create a ThresholdConfig with custom values.

    Args:
        default_threshold: Default delay threshold in days
        mild_threshold: Upper bound for mild severity
        moderate_threshold: Upper bound for moderate severity
        department_thresholds: Department-specific thresholds
        doctor_thresholds: Doctor-specific thresholds

    Returns:
        New ThresholdConfig instance
    """
    return ThresholdConfig(
        default_threshold=default_threshold,
        mild_threshold=mild_threshold,
        moderate_threshold=moderate_threshold,
        department_thresholds=department_thresholds or {},
        doctor_thresholds=doctor_thresholds or {},
    )
