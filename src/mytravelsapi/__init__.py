from fastapi import FastAPI

import models  # Register every SQLAlchemy model before configuring mappers.
from routes.account_routes import router as accounts_router
from routes.trip_routes import router as trips_router
from routes.trip_files_routes import router as trips_files_router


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
)
app.include_router(accounts_router)
app.include_router(trips_router)
app.include_router(trips_files_router)


def main() -> None:
    import uvicorn

    uvicorn.run("mytravelsapi:app", host="127.0.0.1", port=8000, reload=True)
