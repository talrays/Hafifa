from datetime import date

import pytest
from sqlalchemy import inspect

from app.core.database import SessionLocal, engine, init_db
from app.models.alert import Alert
from app.models.base import Base
from app.models.measurement import Measurement


@pytest.fixture
def db_session():
    Base.metadata.drop_all(bind=engine)
    init_db()
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()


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


def test_measurement_persists(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    db_session.commit()

    stored = db_session.get(Measurement, measurement.id)
    assert stored is not None
    assert stored.city == "Tel Mond"
    assert stored.date == date(2024, 11, 23)


def test_measurement_indexes_exist(db_session) -> None:
    indexes = inspect(engine).get_indexes("measurements")
    indexed_columns = {tuple(index["column_names"]) for index in indexes}
    assert ("date",) in indexed_columns
    assert ("city",) in indexed_columns


def test_alert_persists_with_measurement(db_session) -> None:
    measurement = _measurement()
    db_session.add(measurement)
    db_session.commit()

    alert = Alert(measurement_id=measurement.id)
    db_session.add(alert)
    db_session.commit()

    stored = db_session.get(Alert, alert.id)
    assert stored is not None
    assert stored.measurement_id == measurement.id
    assert stored.measurement.city == "Tel Mond"
