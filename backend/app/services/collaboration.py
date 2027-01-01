from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Group, User
from app.repositories import group_memberships, groups, users
from app.repositories.expenses import list_for_group
from app.schemas.collaboration import GroupAccessRead


def get_access(
    db: Session,
    *,
    group_id: int,
    user_id: int,
) -> GroupAccessRead:
    group = _get_accessible_group(db, group_id, user_id)
    owner = db.get(User, group.owner_id) if group.owner_id is not None else None
    if owner is None:
        raise HTTPException(status_code=409, detail="This group has no assigned owner.")
    return GroupAccessRead(
        owner=owner,
        collaborators=group_memberships.list_users(db, group.id),
    )


def add_collaborator(
    db: Session,
    *,
    group_id: int,
    actor_id: int,
    username: str,
) -> User:
    group = _get_accessible_group(db, group_id, actor_id)
    invited_user = users.get_by_username(db, username.strip().casefold())
    if invited_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No account found for that username. Ask them to register first.",
        )
    if invited_user.id == group.owner_id:
        raise HTTPException(status_code=409, detail="The group owner already has access.")
    if group_memberships.get(db, group.id, invited_user.id) is not None:
        raise HTTPException(status_code=409, detail="That user already has access.")
    try:
        group_memberships.add(db, group.id, invited_user.id)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="That user already has access.") from error
    return invited_user


def remove_collaborator(
    db: Session,
    *,
    group_id: int,
    actor_id: int,
    collaborator_id: int,
) -> None:
    group = _get_accessible_group(db, group_id, actor_id)
    if collaborator_id == group.owner_id:
        raise HTTPException(status_code=409, detail="The group owner cannot be removed.")
    membership = group_memberships.get(db, group.id, collaborator_id)
    if membership is None:
        raise HTTPException(status_code=404, detail="Collaborator not found.")
    group_memberships.delete(db, membership)


def add_participant(
    db: Session,
    *,
    group_id: int,
    user_id: int,
    name: str,
) -> Group:
    group = _get_accessible_group(db, group_id, user_id)
    cleaned_name = name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=422, detail="Participant name cannot be empty.")
    if any(member.casefold() == cleaned_name.casefold() for member in group.members):
        raise HTTPException(status_code=409, detail="That participant already exists.")
    group.members = [*group.members, cleaned_name]
    db.commit()
    db.refresh(group)
    return group


def remove_participant(
    db: Session,
    *,
    group_id: int,
    user_id: int,
    name: str,
) -> Group:
    group = _get_accessible_group(db, group_id, user_id)
    cleaned_name = name.strip()
    if cleaned_name not in group.members:
        raise HTTPException(status_code=404, detail="Participant not found.")
    if any(
        expense.paid_by == cleaned_name or cleaned_name in expense.participants
        for expense in list_for_group(db, group.id)
    ):
        raise HTTPException(
            status_code=409,
            detail="Remove or edit this participant's expenses before removing them.",
        )
    group.members = [member for member in group.members if member != cleaned_name]
    if not group.members:
        raise HTTPException(
            status_code=422,
            detail="A group must have at least one participant.",
        )
    db.commit()
    db.refresh(group)
    return group


def _get_accessible_group(db: Session, group_id: int, user_id: int) -> Group:
    group = groups.get_accessible(db, group_id, user_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    return group
