import os
from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://root:replace-me@localhost:5432/pump_predictor",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    from app.database import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE IF EXISTS decision_logs "
                "ALTER COLUMN confidence DROP NOT NULL, "
                "ALTER COLUMN rain_probability DROP NOT NULL, "
                "ALTER COLUMN expected_rainfall_mm DROP NOT NULL, "
                "ADD COLUMN IF NOT EXISTS soil_moisture FLOAT, "
                "ADD COLUMN IF NOT EXISTS temperature FLOAT, "
                "ADD COLUMN IF NOT EXISTS humidity FLOAT"
            )
        )