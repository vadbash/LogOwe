from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.repositories import groups
from app.schemas.group import GroupCreate, GroupRead
from app.services.groups import create_group

router = APIRouter(prefix="/api/groups", tags=["groups"])


@router.post("", response_model=GroupRead, status_code=201)
def post_group(
    payload: GroupCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupRead:
    return create_group(
        db,
        name=payload.name,
        members=payload.members,
        currency=payload.currency,
        owner_id=user.id,
    )


@router.get("", response_model=list[GroupRead])
def get_groups(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[GroupRead]:
    return groups.list_accessible(db, user.id)


@router.get("/{group_id}", response_model=GroupRead)
def get_group(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupRead:
    group = groups.get_accessible(db, group_id, user.id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    return group


