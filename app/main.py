from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.api.routes import router

app = FastAPI(title=settings.app_name, debug=settings.debug)

app.include_router(router)

frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
static_dir = Path(__file__).parent / "static"

if frontend_dist.exists():
    app.mount(
        "/",
        StaticFiles(directory=str(frontend_dist), html=True),
        name="frontend",
    )
elif static_dir.exists():
    app.mount(
        "/",
        StaticFiles(directory=str(static_dir), html=True),
        name="static",
    )

Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.chroma_db_dir).mkdir(parents=True, exist_ok=True)
