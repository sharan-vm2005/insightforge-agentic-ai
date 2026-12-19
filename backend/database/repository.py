from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import ResearchReport


def create_report(db: Session,report_data: dict) -> ResearchReport:
    report = ResearchReport(
        **report_data
    )
    try:
        db.add(report)
        db.commit()
        db.refresh(report)
        return report
    except Exception:
        db.rollback()
        raise


def get_report(db: Session,report_id: str
) -> ResearchReport | None:
    return db.get(ResearchReport,report_id)


def list_reports(db: Session,limit: int = 20,offset: int = 0) -> list[ResearchReport]:
    statement = (
        select(ResearchReport)
        .order_by(
            ResearchReport.created_at.desc()
        )
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())

def delete_report(db: Session,report_id: str) -> bool:
    report = get_report(db,report_id)
    if report is None:
        return False

    try:
        db.delete(report)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise