from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    device_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    telemetry: Mapped[list["Telemetry"]] = relationship(back_populates="device")
    decision_logs: Mapped[list["DecisionLog"]] = relationship(back_populates="device")


class Telemetry(Base):
    __tablename__ = "telemetry"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)
    soil_moisture: Mapped[float] = mapped_column(Float)
    temperature: Mapped[float] = mapped_column(Float)
    humidity: Mapped[float] = mapped_column(Float)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, index=True)

    device: Mapped[Device] = relationship(back_populates="telemetry")


class WeatherForecast(Base):
    __tablename__ = "weather_forecasts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    forecast_time: Mapped[datetime] = mapped_column(DateTime, index=True)
    rain_probability: Mapped[float] = mapped_column(Float)
    expected_rainfall_mm: Mapped[float] = mapped_column(Float)
    forecast_temperature: Mapped[float] = mapped_column(Float)
    forecast_humidity: Mapped[float] = mapped_column(Float)
    weather_condition: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class DecisionLog(Base):
    __tablename__ = "decision_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    device_id: Mapped[int | None] = mapped_column(
        ForeignKey("devices.id"), nullable=True, index=True
    )  # Keep nullable only if a device is optional.

    ml_prediction: Mapped[bool] = mapped_column(nullable=False)
    soil_moisture: Mapped[float | None] = mapped_column(Float, nullable=True)
    temperature: Mapped[float | None] = mapped_column(Float, nullable=True)
    humidity: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    rain_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    expected_rainfall_mm: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_decision: Mapped[str] = mapped_column(String(20), nullable=False)
    pump_state: Mapped[str] = mapped_column(String(10), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    device: Mapped["Device"] = relationship(back_populates="decision_logs")