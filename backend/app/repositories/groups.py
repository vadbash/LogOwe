from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Group


def create(
    db: Session,
    *,
    name: str,
    members: list[str],
    currency: str,
) -> Group:
    group = Group(name=name, members=members, currency=currency)
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


def get(db: Session, group_id: int) -> Group | None:
    return db.get(Group, group_id)


def list_all(db: Session) -> list[Group]:
    return list(db.scalars(select(Group).order_by(Group.id)))
