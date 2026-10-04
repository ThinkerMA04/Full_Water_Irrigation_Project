from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.hardware import router as hardware_router, sensor_router
from app.api.routes import router as irrigation_router
from app.api.weather import router as weather_router
from app.database.session import init_db
from app.integrations.http_client import close_http_client, get_http_client


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    get_http_client()
    try:
        yield
    finally:
        await close_http_client()


app = FastAPI(
    title="Smart Irrigation API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(hardware_router, prefix="/api/v1")
app.include_router(sensor_router, prefix="/api/v1")
app.include_router(weather_router, prefix="/api/v1")
app.include_router(irrigation_router, prefix="/api/v1")

