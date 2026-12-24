from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal, engine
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


async def test_measurement_persists(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    await db_session.commit()

    stored = await db_session.get(Measurement, measurement.id)
    assert stored is not None
    assert stored.city == "Tel Mond"
    assert stored.date == date(2024, 11, 23)


async def test_alert_persists_with_measurement(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    await db_session.commit()

    alert = Alert(measurement_id=measurement.id)
    db_session.add(alert)
    await db_session.commit()

    stored = await db_session.get(Alert, alert.id)
    assert stored is not None
    assert stored.measurement_id == measurement.id
    assert stored.measurement.city == "Tel Mond"


async def test_alert_requires_existing_measurement(db_session) -> None:
    db_session.add(Alert(measurement_id=99999))

    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()


async def test_alert_is_unique_per_measurement(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    await db_session.commit()
    measurement_id = measurement.id

    db_session.add(Alert(measurement_id=measurement_id))
    await db_session.commit()

    db_session.add(Alert(measurement_id=measurement_id))
    with pytest.raises(IntegrityError):
        await db_session.commit()

    await db_session.rollback()
