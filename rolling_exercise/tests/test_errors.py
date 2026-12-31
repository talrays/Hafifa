from src.core.error_handlers import client_error_detail
from src.core.exceptions import CsvFormatError


def test_client_error_detail_uses_predetermined_message() -> None:
    assert (
        client_error_detail(CsvFormatError(), CsvFormatError.message)
        == "Failed to parse CSV file."
    )


def test_client_error_detail_appends_truncated_extra() -> None:
    extra = "x" * 600
    detail = client_error_detail(CsvFormatError(extra), CsvFormatError.message)

    assert detail.startswith("Failed to parse CSV file. ")
    assert detail.endswith("x" * 500)
    assert len(detail) == len("Failed to parse CSV file. ") + 500
