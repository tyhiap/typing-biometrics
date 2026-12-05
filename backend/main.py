
from fastapi import FastAPI
from fastapi.responses import FileResponse

from pathlib import Path
from contextlib import asynccontextmanager

from backend.routes import router
from backend.storage import initialize_csv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INDEX_FILE = PROJECT_ROOT / "index.html"

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_csv()
    yield

app = FastAPI(
    title="Keystroke Biometrics API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)

@app.get("/")
def serve_frontend():
    if not INDEX_FILE.exists():
        return {
            "message": "API running, but index.html was not found."
        }
    return FileResponse(INDEX_FILE)
