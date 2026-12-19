import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from sqlalchemy.orm import Session
from pydantic import ValidationError
from backend.database.connection import get_db
from backend.services.research_service import (
    execute_research
)
from schemas.research import ResearchRequest
from schemas.api import ReportResponse
from tools.csv_analyzer import MAX_CSV_SIZE


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/research",
    tags=["Research"]
)


def process_research(
    request: ResearchRequest,
    db: Session
):

    if request.csv_data:
        csv_size = len(request.csv_data.encode("utf-8"))
        if csv_size > MAX_CSV_SIZE:
            raise HTTPException(
                status_code=413,
                detail="CSV file exceeds 5 MB"
            )

    try:
        return execute_research(
            request=request,
            db=db
        )
    except NotImplementedError as exc:
        raise HTTPException(status_code=501,detail=str(exc)) from exc

    except Exception as exc:
        logger.exception("Research execution failed")
        raise HTTPException(
            status_code=500,
            detail=(
                "Research execution failed. "
                "Check application logs."
            )
        ) from exc


@router.post(
    "",
    response_model=ReportResponse,
    status_code=201
)
def create_research(
    request: ResearchRequest,
    db: Session = Depends(get_db)
):
    return process_research(
        request=request,
        db=db
    )


@router.post(
    "/upload",
    response_model=ReportResponse,
    status_code=201
)
def research_with_upload(
    query: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    filename = file.filename or ""
    if not filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400,detail="Only CSV files are supported")

    try:
        content = file.file.read(
            MAX_CSV_SIZE + 1
        )
    finally:
        file.file.close()

    if len(content) > MAX_CSV_SIZE:
        raise HTTPException(status_code=413,detail="CSV file exceeds 5 MB")
    try:
        csv_data = content.decode(
            "utf-8-sig"
        )
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400,detail="CSV must use UTF-8 encoding") from exc

    if not csv_data.strip():
        raise HTTPException(status_code=400,detail="CSV file is empty")

    try:
        request = ResearchRequest(query=query,csv_data=csv_data)
    except ValidationError as exc:
        raise HTTPException(status_code=422,detail="Invalid research request") from exc
    return process_research(request=request,db=db)