class AppError(Exception):
    message: str


class CsvFormatError(AppError):
    message = "Failed to parse CSV file."
