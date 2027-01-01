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


def get(db: Session, expense_id: int) -> Expense | None:
    return db.get(Expense, expense_id)


def save(db: Session, expense: Expense) -> Expense:
    db.commit()
    db.refresh(expense)
    return expense


def delete(db: Session, expense: Expense) -> None:
    db.delete(expense)
    db.commit()
