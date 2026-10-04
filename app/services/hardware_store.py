from sqlalchemy import select

from app.database.models import Device, Telemetry
from app.database.session import SessionLocal
from app.schemas.hardware import HardwareLatestResponse, HardwareTelemetry


class DatabaseHardwareStore:
    def save_telemetry(self, telemetry: HardwareTelemetry) -> HardwareLatestResponse:
        with SessionLocal() as db:
            device = db.scalar(
                select(Device).where(Device.device_id == telemetry.device_id)
            )
            if device is None:
                device = Device(device_id=telemetry.device_id)
                db.add(device)
                db.flush()

            record = Telemetry(
                device_id=device.id,
                soil_moisture=telemetry.soil_moisture,
                temperature=telemetry.temperature,
                humidity=telemetry.humidity,
                recorded_at=telemetry.timestamp,
            )
            db.add(record)
            db.commit()

            return HardwareLatestResponse(
                device_id=device.device_id,
                soil_moisture=record.soil_moisture,
                temperature=record.temperature,
                humidity=record.humidity,
                timestamp=record.recorded_at,
            )

    def get_latest(self, device_id: str) -> HardwareLatestResponse | None:
        with SessionLocal() as db:
            statement = (
                select(Device, Telemetry)
                .join(Telemetry, Telemetry.device_id == Device.id)
                .where(Device.device_id == device_id)
                .order_by(Telemetry.recorded_at.desc())
                .limit(1)
            )
            result = db.execute(statement).first()
            if result is None:
                return None

            device, record = result
            return HardwareLatestResponse(
                device_id=device.device_id,
                soil_moisture=record.soil_moisture,
                temperature=record.temperature,
                humidity=record.humidity,
                timestamp=record.recorded_at,
            )


hardware_store = DatabaseHardwareStore()
