from datetime import date

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from calculate_aqi import calculate_aqi
from src.core.config import settings
from src.models import Alert, Measurement
from tests.conftest import air_quality_csv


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
    assert measurement.pm25 == pytest.approx(10)
    assert measurement.no2 == pytest.approx(20)
    assert measurement.co2 == pytest.approx(2)
    assert measurement.aqi == pytest.approx(aqi)
    assert measurement.aqi_level == aqi_level
    assert measurement.alert is None


async def test_upload_creates_alert_when_aqi_over_threshold(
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
    body = response.json()
    assert body["saved"] == 1
    assert body["skipped"] == 0
    assert body["alerts"] == 1

    measurement = (await db_session.execute(select(Measurement))).scalar_one()
    assert measurement.aqi > settings.alerts.aqi_threshold
    assert measurement.alert is not None
    alert_count = await db_session.scalar(select(func.count()).select_from(Alert))
    assert alert_count == 1


async def test_upload_skips_corrupt_rows(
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
                ),
                "text/csv",
            )
        },
    )

    assert response.status_code == 200
    assert response.json() == {"saved": 1, "skipped": 1, "alerts": 0}
    saved = await db_session.scalar(select(func.count()).select_from(Measurement))
    assert saved == 1


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"foo,bar\n1,2\n",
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
