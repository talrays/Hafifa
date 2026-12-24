from datetime import date

import pytest
from sqlalchemy import inspect
from sqlalchemy.orm import selectinload

from app.core.database import SessionLocal, engine, init_db
from app.models import Alert, Base, Measurement


@pytest.fixture
async def db_session():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        yield session


def _measurement() -> Measurement:
    return Measurement(
        date=date(2024, 11, 23),
        city="Tel Mond",
        pm25=60.0,
        no2=85.0,
        co2=410.0,
        aqi=120.0,
        aqi_level="Unhealthy for Sensitive Groups",
    )


@pytest.mark.asyncio
async def test_measurement_persists(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    await db_session.commit()

    stored = await db_session.get(Measurement, measurement.id)
    assert stored is not None
    assert stored.city == "Tel Mond"
    assert stored.date == date(2024, 11, 23)


@pytest.mark.asyncio
async def test_measurement_indexes_exist() -> None:
    await init_db()

    async with engine.connect() as connection:
        indexes = await connection.run_sync(
            lambda sync_connection: inspect(sync_connection).get_indexes(
                "measurements"
            )
        )

    indexed_columns = {tuple(index["column_names"]) for index in indexes}
    assert ("date",) in indexed_columns
    assert ("city",) in indexed_columns


@pytest.mark.asyncio
async def test_alert_persists_with_measurement(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    await db_session.commit()

    alert = Alert(measurement_id=measurement.id)
    db_session.add(alert)
    await db_session.commit()

    stored = await db_session.get(
        Alert, alert.id, options=[selectinload(Alert.measurement)]
    )
    assert stored is not None
    assert stored.measurement_id == measurement.id
    assert stored.measurement.city == "Tel Mond"
