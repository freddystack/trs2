from fastapi import FastAPI

import models  # Register every SQLAlchemy model before configuring mappers.
from routes.account_routes import router as accounts_router

app = FastAPI(title="MyTravels API", version="0.1.0")
app.include_router(accounts_router)


def main() -> None:
    import uvicorn

    uvicorn.run("mytravelsapi:app", host="127.0.0.1", port=8000, reload=True)
