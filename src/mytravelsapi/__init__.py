from contextlib import asynccontextmanager
import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi import FastAPI

import models  # Register every SQLAlchemy model before configuring mappers.
from routes.account_routes import router as accounts_router
from routes.trip_routes import router as trips_router
from routes.trip_files_routes import router as trips_files_router


PROJECT_ROOT = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Apply pending schema changes before accepting requests.
    alembic_config = Config(str(PROJECT_ROOT / "alembic.ini"))
    try:
        command.upgrade(alembic_config, "head")
    except Exception:
        logger.exception("Alembic migration failed during application startup")
        raise
    yield


tags_metadata = [
    {
        "name": "accounts",
        "description": "Operaciones CRUD para las cuentas de los usuarios.",
    }
]

app = FastAPI(
    title="MyTravels API",
    description="API para gestionar viajes y cuentas de MyTravels.",
    version="0.1.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)
app.include_router(accounts_router)
app.include_router(trips_router)
app.include_router(trips_files_router)


def main() -> None:
    import uvicorn

    uvicorn.run("mytravelsapi:app", host="127.0.0.1", port=8000, reload=True)
