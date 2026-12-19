import logging
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session
from backend.database.connection import get_db
from backend.database.repository import (get_report,list_reports,delete_report)

from fastapi.responses import Response
from backend.services.report_service import (
    generate_pdf
)
from schemas.api import ReportSummary,ReportResponse,DeleteResponse



router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


@router.get("",response_model=list[ReportSummary])
def get_all_reports(
    limit: int = Query(default=20,ge=1,le=100),
    offset: int = Query(default=0,ge=0),
    db: Session = Depends(get_db)
):

    return list_reports(
        db=db,
        limit=limit,
        offset=offset
    )

@router.get(
    "/{report_id}",
    response_model=ReportResponse
)
def get_report_by_id(
    report_id: str,
    db: Session = Depends(get_db)
):
    report = get_report(db=db,report_id=report_id)

    if report is None:
        raise HTTPException(status_code=404,detail="Report not found")
    return report


@router.delete(
    "/{report_id}",
    response_model=DeleteResponse
)
def remove_report(
    report_id: str,
    db: Session = Depends(get_db)
):
    deleted = delete_report(db=db,report_id=report_id)
    if not deleted:
        raise HTTPException(status_code=404,detail="Report not found")

    return DeleteResponse(message="Report deleted successfully",report_id=report_id)

logger = logging.getLogger(__name__)


@router.get(
    "/{report_id}/pdf",
    response_class=Response,
    responses={
        200: {
            "content": {
                "application/pdf": {}
            }
        }
    }
)
def download_report_pdf(report_id: str,db: Session = Depends(get_db)):
    report = get_report(
        db=db,
        report_id=report_id
    )

    if report is None:
        raise HTTPException(status_code=404,detail="Report not found")

    try:
        pdf_bytes = generate_pdf(report)
    except Exception as exc:
        logger.exception("PDF generation failed")
        raise HTTPException(status_code=500,detail="Unable to generate PDF report") from exc

    filename = (
        f"insightforge_{report.id}.pdf"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                f'attachment; filename="{filename}"'
            ),
            "Cache-Control": "no-store"
        }
    )