class AppError(Exception):
    pass


class CsvFormatError(AppError):
    """Raised when the uploaded file is not a usable air-quality CSV."""
