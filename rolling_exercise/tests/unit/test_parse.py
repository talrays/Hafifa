import pytest

from src.core.exceptions import CsvFormatError
from src.services.ingest import _parse_air_quality_csv
from tests.helpers import air_quality_csv


def test_parse_skips_corrupt_rows() -> None:
    rows, skipped = _parse_air_quality_csv(
        air_quality_csv(
            "2024-11-20,Haifa,10,20,2",
            "not-a-date,Haifa,10,20,2",
            "2024-11-20,,10,20,2",
            "2024-11-20,Haifa,bad,20,2",
        )
    )

    assert skipped == 3
    assert [row.city for row in rows] == ["Haifa"]


@pytest.mark.parametrize(
    "content",
    [
        b"",
        air_quality_csv("2024-11-20,Haifa,10,20,2", header="date,city,PM2.5,NO2"),
        b"\xff\xfe",
    ],
)
def test_parse_rejects_unusable_csv(content: bytes) -> None:
    with pytest.raises(CsvFormatError):
        _parse_air_quality_csv(content)
