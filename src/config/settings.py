"""Configuration management for DiagnosisDelay Detector."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from src.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class Config:
    """Main configuration class."""

    # Database settings
    db_path: str = "data/diagnosis_delay.db"

    # Detection settings
    default_threshold: int = 3
    mild_threshold: int = 3
    moderate_threshold: int = 7

    # Department-specific thresholds
    department_thresholds: Dict[str, int] = field(default_factory=dict)

    # Doctor-specific thresholds
    doctor_thresholds: Dict[str, int] = field(default_factory=dict)

    # Output settings
    output_dir: str = "data"
    report_template: str = "templates/report.html"

    # Logging settings
    log_level: str = "INFO"
    log_dir: str = "logs"

    # Import settings
    default_encoding: str = "utf-8-sig"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create Config from dictionary.

        Args:
            data: Configuration dictionary

        Returns:
            Config instance
        """
        return cls(
            db_path=data.get("db_path", "data/diagnosis_delay.db"),
            default_threshold=data.get("default_threshold", 3),
            mild_threshold=data.get("mild_threshold", 3),
            moderate_threshold=data.get("moderate_threshold", 7),
            department_thresholds=data.get("department_thresholds", {}),
            doctor_thresholds=data.get("doctor_thresholds", {}),
            output_dir=data.get("output_dir", "data"),
            report_template=data.get("report_template", "templates/report.html"),
            log_level=data.get("log_level", "INFO"),
            log_dir=data.get("log_dir", "logs"),
            default_encoding=data.get("default_encoding", "utf-8-sig"),
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert Config to dictionary.

        Returns:
            Configuration dictionary
        """
        return {
            "db_path": self.db_path,
            "default_threshold": self.default_threshold,
            "mild_threshold": self.mild_threshold,
            "moderate_threshold": self.moderate_threshold,
            "department_thresholds": self.department_thresholds,
            "doctor_thresholds": self.doctor_thresholds,
            "output_dir": self.output_dir,
            "report_template": self.report_template,
            "log_level": self.log_level,
            "log_dir": self.log_dir,
            "default_encoding": self.default_encoding,
        }


# Global configuration instance
_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global configuration instance.

    Returns:
        Global Config instance
    """
    global _config
    if _config is None:
        _config = Config()
    return _config


def load_config(config_path: str) -> Config:
    """Load configuration from YAML file.

    Args:
        config_path: Path to YAML configuration file

    Returns:
        Loaded Config instance
    """
    path = Path(config_path)
    if not path.exists():
        logger.warning(f"Config file not found: {config_path}, using defaults")
        return get_config()

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if not data:
            return get_config()

        config = Config.from_dict(data)
        global _config
        _config = config
        logger.info(f"Loaded configuration from {config_path}")
        return config

    except Exception as e:
        logger.error(f"Error loading config: {e}")
        return get_config()


def set_config(config: Config) -> None:
    """Set the global configuration.

    Args:
        config: Config instance to set as global
    """
    global _config
    _config = config


def validate_config(config: Config) -> bool:
    """Validate configuration values.

    Args:
        config: Config instance to validate

    Returns:
        True if valid

    Raises:
        ValueError: If validation fails
    """
    if config.default_threshold < 0:
        raise ValueError("default_threshold must be non-negative")

    if config.mild_threshold < 0:
        raise ValueError("mild_threshold must be non-negative")

    if config.moderate_threshold < config.mild_threshold:
        raise ValueError("moderate_threshold must be >= mild_threshold")

    if config.db_path:
        db_dir = Path(config.db_path).parent
        if not db_dir.exists():
            try:
                db_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                logger.warning(f"Could not create database directory: {e}")

    return True


def get_default_config_path() -> Optional[str]:
    """Get the default config file path.

    Returns:
        Path to default config or None
    """
    possible_paths = [
        "config.yaml",
        "config.yml",
        ".diagnosis_delay.yaml",
        ".diagnosis_delay.yml",
    ]

    for path_str in possible_paths:
        path = Path(path_str)
        if path.exists():
            return str(path)

    return None
