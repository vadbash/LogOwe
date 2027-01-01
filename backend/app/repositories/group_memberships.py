from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import GroupMembership, User


def list_users(db: Session, group_id: int) -> list[User]:
    return list(
        db.scalars(
            select(User)
            .join(GroupMembership, GroupMembership.user_id == User.id)
            .where(GroupMembership.group_id == group_id)
            .order_by(User.username)
        )
    )


def get(db: Session, group_id: int, user_id: int) -> GroupMembership | None:
    return db.get(GroupMembership, (group_id, user_id))


def add(db: Session, group_id: int, user_id: int) -> GroupMembership:
    membership = GroupMembership(group_id=group_id, user_id=user_id)
    db.add(membership)
    db.commit()
    return membership


def delete(db: Session, membership: GroupMembership) -> None:
    db.delete(membership)
    db.commit()
