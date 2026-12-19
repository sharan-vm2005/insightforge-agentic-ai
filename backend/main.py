import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from config.settings import settings
from backend.database.connection import init_db
from backend.routes import (health,research,reports)


logging.basicConfig(
    level=( logging.DEBUG if settings.debug else logging.INFO),
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )
)

# Avoid verbose HTTP client debug logs.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("google_genai").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("InsightForge API started")
    yield
    logger.info("InsightForge API stopped")


app = FastAPI(
    title="InsightForge API",
    description=(
        "Multi-Agent Business Research "
        "and Intelligence Platform"
    ),
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(health.router)
app.include_router(research.router)
app.include_router(reports.router)

@app.get("/",tags=["General"])
def root():
    return {
        "application": "InsightForge",
        "version": "1.0.0",
        "message": (
            "Multi-Agent Business Research "
            "and Intelligence Platform"
        ),
        "documentation": "/docs",
        "health": "/health"
    }


if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host="http://127.0.0.1",port=8001)