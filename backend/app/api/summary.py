from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.summary import GroupSummary
from app.services.expenses import summarize_group

router = APIRouter(prefix="/api/groups", tags=["summary"])


@router.get("/{group_id}/summary", response_model=GroupSummary)
def get_summary(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupSummary:
    return summarize_group(db, group_id, user.id)
