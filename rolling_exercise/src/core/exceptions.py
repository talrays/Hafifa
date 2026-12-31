class AppError(Exception):
    pass


class CsvFormatError(AppError):
    """Raised when the uploaded file is not a usable air-quality CSV."""


class CityNotFound(AppError):
    """Raised when a queried city has no stored measurements."""

    def __init__(self, city: str) -> None:
        self.city = city
        super().__init__(f"City '{city}' not found")
