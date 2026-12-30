from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Expense


def create(db: Session, **values: object) -> Expense:
    expense = Expense(**values)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def list_for_group(db: Session, group_id: int) -> list[Expense]:
    return list(
        db.scalars(
            select(Expense)
            .where(Expense.group_id == group_id)
            .order_by(Expense.id)
        )
    )
