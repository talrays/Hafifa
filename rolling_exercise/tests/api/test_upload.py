from datetime import date

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from calculate_aqi import calculate_aqi
from src.core.config import settings
from src.models import Alert, Measurement
from tests.helpers import air_quality_csv, city_rows


async def test_upload_saves_valid_rows(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/upload",
        files={"file": ("air.csv", air_quality_csv("2024-11-20,Haifa,10,20,2"), "text/csv")},
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 1, "skipped": 0, "alerts": 0}

    measurement = (await db_session.execute(select(Measurement))).scalar_one()
    aqi, aqi_level = calculate_aqi(10, 20, 2)
    assert measurement.city == "Haifa"
    assert measurement.date == date(2024, 11, 20)
    assert measurement.aqi == pytest.approx(aqi)
    assert measurement.aqi_level == aqi_level
    assert measurement.alert is None


async def test_upload_creates_alert_above_threshold(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/upload",
        files={
            "file": (
                "air.csv",
                air_quality_csv("2024-11-20,Haifa,400,10,1"),
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 1, "skipped": 0, "alerts": 1}

    measurement = (await db_session.execute(select(Measurement))).scalar_one()
    assert measurement.aqi > settings.alerts.aqi_threshold
    assert measurement.alert is not None
    assert await db_session.scalar(select(func.count()).select_from(Alert)) == 1


async def test_upload_does_not_alert_at_threshold(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/upload",
        files={
            "file": (
                "air.csv",
                air_quality_csv("2024-11-20,Haifa,250.4,0,0"),
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 1, "skipped": 0, "alerts": 0}

    measurement = (await db_session.execute(select(Measurement))).scalar_one()
    assert measurement.aqi == pytest.approx(settings.alerts.aqi_threshold)
    assert measurement.alert is None


async def test_upload_counts_saved_skipped_and_alerts(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/upload",
        files={
            "file": (
                "air.csv",
                air_quality_csv(
                    "2024-11-20,Haifa,10,20,2",
                    "bad,Haifa,10,20,2",
                    "2024-11-20,Netanya,400,10,1",
                ),
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 2, "skipped": 1, "alerts": 1}
    assert await db_session.scalar(select(func.count()).select_from(Measurement)) == 2
    assert await db_session.scalar(select(func.count()).select_from(Alert)) == 1


@pytest.mark.parametrize(
    "content",
    [
        b"",
        air_quality_csv("2024-11-20,Haifa,10,20,2", header="date,city,PM2.5,NO2"),
        b"\xff\xfe",
    ],
)
async def test_upload_rejects_unusable_csv(
    client: AsyncClient, content: bytes
) -> None:
    response = await client.post(
        "/upload",
        files={"file": ("air.csv", content, "text/csv")},
    )

    assert response.status_code == 400
    detail = response.json()["detail"]
    assert detail.startswith("Failed to parse CSV file.")
    if content == b"\xff\xfe":
        assert detail != "Failed to parse CSV file."


async def test_upload_header_only_file_saves_nothing(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    response = await client.post(
        "/upload",
        files={"file": ("air.csv", air_quality_csv(), "text/csv")},
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 0, "skipped": 0, "alerts": 0}
    assert await db_session.scalar(select(func.count()).select_from(Measurement)) == 0


async def test_upload_saves_a_huge_csv(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    row_count = 10_000
    response = await client.post(
        "/upload",
        files={"file": ("huge.csv", air_quality_csv(*city_rows("City", row_count)), "text/csv")},
    )

    assert response.status_code == 200
    assert response.json() == {"saved": row_count, "skipped": 0, "alerts": 0}
    assert (
        await db_session.scalar(select(func.count()).select_from(Measurement))
        == row_count
    )
