from src.core.error_handlers import client_error_detail


def test_client_error_detail_truncates_extra_to_500_chars() -> None:
    extra = "x" * 600
    detail = client_error_detail(Exception(extra), "fixed message")

    assert detail == "fixed message " + "x" * 500
