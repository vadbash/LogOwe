from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.summary import GroupSummary
from app.services.expenses import summarize_group

router = APIRouter(prefix="/api/groups", tags=["summary"])


@router.get("/{group_id}/summary", response_model=GroupSummary)
def get_summary(group_id: int, db: Session = Depends(get_db)) -> GroupSummary:
    return summarize_group(db, group_id)
