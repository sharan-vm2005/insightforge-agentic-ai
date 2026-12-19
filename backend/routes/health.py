from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy import text
from sqlalchemy.orm import Session
from config.settings import settings
from backend.database.connection import get_db
from schemas.api import HealthResponse


router = APIRouter(tags=["Health"])


@router.get("/health",response_model=HealthResponse)
def health_check(
    db: Session = Depends(get_db)
):
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from exc

    return HealthResponse(
        status="healthy",
        application=settings.app_name,
        environment=settings.app_env,
        execution_mode=settings.execution_mode,
        llm_provider=settings.llm_provider,
        database="connected"
    )