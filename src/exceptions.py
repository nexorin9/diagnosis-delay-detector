"""Custom exceptions for DiagnosisDelay Detector."""


class DiagnosisDelayError(Exception):
    """Base exception for DiagnosisDelay Detector."""

    def __init__(self, message: str, code: str = "UNKNOWN"):
        """Initialize error.

        Args:
            message: Error message
            code: Error code
        """
        self.message = message
        self.code = code
        super().__init__(f"[{code}] {message}")


class ValidationError(DiagnosisDelayError):
    """Validation error exception."""

    def __init__(self, message: str, field: str = ""):
        """Initialize validation error.

        Args:
            message: Error message
            field: Field that failed validation
        """
        self.field = field
        super().__init__(message, code="VALIDATION_ERROR")


class ImportError(DiagnosisDelayError):
    """Import error exception."""

    def __init__(self, message: str, file_path: str = ""):
        """Initialize import error.

        Args:
            message: Error message
            file_path: File that failed to import
        """
        self.file_path = file_path
        super().__init__(message, code="IMPORT_ERROR")


class DatabaseError(DiagnosisDelayError):
    """Database error exception."""

    def __init__(self, message: str, db_path: str = ""):
        """Initialize database error.

        Args:
            message: Error message
            db_path: Database path
        """
        self.db_path = db_path
        super().__init__(message, code="DATABASE_ERROR")


class DetectionError(DiagnosisDelayError):
    """Detection error exception."""

    def __init__(self, message: str):
        """Initialize detection error.

        Args:
            message: Error message
        """
        super().__init__(message, code="DETECTION_ERROR")


class ConfigurationError(DiagnosisDelayError):
    """Configuration error exception."""

    def __init__(self, message: str, config_path: str = ""):
        """Initialize configuration error.

        Args:
            message: Error message
            config_path: Configuration file path
        """
        self.config_path = config_path
        super().__init__(message, code="CONFIG_ERROR")
