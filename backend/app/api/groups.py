from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import groups
from app.schemas.group import GroupCreate, GroupRead
from app.services.groups import create_group

router = APIRouter(prefix="/api/groups", tags=["groups"])


@router.post("", response_model=GroupRead, status_code=201)
def post_group(payload: GroupCreate, db: Session = Depends(get_db)) -> GroupRead:
    return create_group(
        db,
        name=payload.name,
        members=payload.members,
        currency=payload.currency,
    )


@router.get("", response_model=list[GroupRead])
def get_groups(db: Session = Depends(get_db)) -> list[GroupRead]:
    return groups.list_all(db)


@router.get("/{group_id}", response_model=GroupRead)
def get_group(group_id: int, db: Session = Depends(get_db)) -> GroupRead:
    group = groups.get(db, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    return group


