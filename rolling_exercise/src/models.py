"""SQLAlchemy ORM models."""

from datetime import date

from sqlalchemy import Date, Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Measurement(Base):
    __tablename__ = "measurements"

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    city: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    pm25: Mapped[float] = mapped_column(Float, nullable=False)
    no2: Mapped[float] = mapped_column(Float, nullable=False)
    co2: Mapped[float] = mapped_column(Float, nullable=False)
    aqi: Mapped[float] = mapped_column(Float, nullable=False)
    aqi_level: Mapped[str] = mapped_column(String(64), nullable=False)

    alert: Mapped["Alert | None"] = relationship(
        back_populates="measurement",
        uselist=False,
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    measurement_id: Mapped[int] = mapped_column(
        ForeignKey("measurements.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )

    measurement: Mapped[Measurement] = relationship(
        back_populates="alert",
        lazy="selectin",
    )
