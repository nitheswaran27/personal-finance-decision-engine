from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router
from app.core.audit import init_db
from app.core.config import get_db_path

app = FastAPI(title="Personal Finance Decision Engine", version="1.0.0")


@app.on_event("startup")
def startup() -> None:
    init_db(get_db_path())


app.include_router(router)
