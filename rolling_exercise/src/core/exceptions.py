class AppError(Exception):
    pass


class CsvFormatError(AppError):
    message = "Failed to parse CSV file."
