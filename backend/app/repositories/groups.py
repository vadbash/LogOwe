from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from app.models import Group, GroupMembership


def create(
    db: Session,
    *,
    name: str,
    members: list[str],
    currency: str,
    owner_id: int,
) -> Group:
    group = Group(name=name, members=members, currency=currency, owner_id=owner_id)
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


def get_accessible(db: Session, group_id: int, user_id: int) -> Group | None:
    return db.scalar(
        select(Group)
        .outerjoin(GroupMembership, GroupMembership.group_id == Group.id)
        .where(
            Group.id == group_id,
            or_(Group.owner_id == user_id, GroupMembership.user_id == user_id),
        )
    )


def list_accessible(db: Session, user_id: int) -> list[Group]:
    return list(
        db.scalars(
            select(Group)
            .outerjoin(GroupMembership, GroupMembership.group_id == Group.id)
            .where(
                or_(Group.owner_id == user_id, GroupMembership.user_id == user_id)
            )
            .distinct()
            .order_by(Group.id)
        )
    )


def claim_unowned(db: Session, owner_id: int) -> None:
    db.execute(
        update(Group)
        .where(Group.owner_id.is_(None))
        .values(owner_id=owner_id)
    )
