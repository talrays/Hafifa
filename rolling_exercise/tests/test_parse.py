import pytest

from src.core.exceptions import CsvFormatError
from src.services.ingest import _parse_air_quality_csv
from tests.conftest import air_quality_csv


def test_parse_keeps_valid_rows() -> None:
    rows, skipped = _parse_air_quality_csv(
        air_quality_csv("2024-11-20,Haifa,10,20,2")
    )

    assert skipped == 0
    assert len(rows) == 1
    assert rows[0].city == "Haifa"
    assert rows[0].date.isoformat() == "2024-11-20"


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


def test_parse_allows_extra_columns() -> None:
    rows, skipped = _parse_air_quality_csv(
        air_quality_csv(
            "2024-11-20,Haifa,10,20,2,note",
            header="date,city,PM2.5,NO2,CO2,extra",
        )
    )

    assert skipped == 0
    assert len(rows) == 1


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"foo,bar\n1,2\n",
        air_quality_csv("2024-11-20,Haifa,10,20,2", header="date,city,PM2.5,NO2"),
    ],
)
def test_parse_rejects_unusable_csv(content: bytes) -> None:
    with pytest.raises(CsvFormatError):
        _parse_air_quality_csv(content)


def test_parse_rejects_invalid_encoding() -> None:
    with pytest.raises(CsvFormatError) as exc_info:
        _parse_air_quality_csv(b"\xff\xfe")

    assert str(exc_info.value)
