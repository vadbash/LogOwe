from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.schemas.collaboration import (
    GroupAccessRead,
    InviteRequest,
    ParticipantRequest,
)
from app.schemas.group import GroupRead
from app.services import collaboration

router = APIRouter(prefix="/api/groups", tags=["collaboration"])


@router.get("/{group_id}/access", response_model=GroupAccessRead)
def get_group_access(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupAccessRead:
    return collaboration.get_access(db, group_id=group_id, user_id=user.id)


@router.post("/{group_id}/access", response_model=GroupAccessRead, status_code=201)
def post_group_access(
    group_id: int,
    payload: InviteRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupAccessRead:
    collaboration.add_collaborator(
        db,
        group_id=group_id,
        actor_id=user.id,
        username=payload.username,
    )
    return collaboration.get_access(db, group_id=group_id, user_id=user.id)


@router.delete("/{group_id}/access/{collaborator_id}")
def delete_group_access(
    group_id: int,
    collaborator_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, str]:
    collaboration.remove_collaborator(
        db,
        group_id=group_id,
        actor_id=user.id,
        collaborator_id=collaborator_id,
    )
    return {"message": "Collaborator removed."}


@router.post("/{group_id}/participants", response_model=GroupRead)
def post_group_participant(
    group_id: int,
    payload: ParticipantRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupRead:
    return collaboration.add_participant(
        db,
        group_id=group_id,
        user_id=user.id,
        name=payload.name,
    )


@router.delete("/{group_id}/participants", response_model=GroupRead)
def delete_group_participant(
    group_id: int,
    payload: ParticipantRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> GroupRead:
    return collaboration.remove_participant(
        db,
        group_id=group_id,
        user_id=user.id,
        name=payload.name,
    )
