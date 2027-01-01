from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Expense
from app.repositories import expenses, groups
from app.schemas.currency import CurrencyCode
from app.schemas.summary import Balance, GroupSummary
from app.services.debt_simplifier import simplify_debts


def create_expense(
    db: Session,
    *,
    group_id: int,
    description: str,
    amount: Decimal,
    paid_by: str,
    participants: list[str],
    user_id: int,
) -> Expense:
    group = groups.get_accessible(db, group_id, user_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    _validate_expense(group.members, paid_by, participants)
    return expenses.create(
        db,
        group_id=group_id,
        description=description.strip(),
        amount=amount,
        paid_by=paid_by,
        participants=list(dict.fromkeys(participants)),
    )


def summarize_group(db: Session, group_id: int, user_id: int) -> GroupSummary:
    group = groups.get_accessible(db, group_id, user_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    balances_cents = {member: 0 for member in group.members}
    for expense in expenses.list_for_group(db, group_id):
        amount_cents = int(expense.amount * 100)
        share, remainder = divmod(amount_cents, len(expense.participants))
        balances_cents[expense.paid_by] += amount_cents
        for index, member in enumerate(expense.participants):
            balances_cents[member] -= share + (index < remainder)
    balances = {
        member: Decimal(amount_cents) / 100
        for member, amount_cents in balances_cents.items()
    }
    return GroupSummary(
        group_id=group_id,
        currency=CurrencyCode(group.currency),
        balances=[Balance(member=name, amount=amount) for name, amount in balances.items()],
        settlements=simplify_debts(balances),
    )


def update_expense(
    db: Session,
    *,
    expense_id: int,
    user_id: int,
    description: str,
    amount: Decimal,
    paid_by: str,
    participants: list[str],
) -> Expense:
    expense = expenses.get(db, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    group = groups.get_accessible(db, expense.group_id, user_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    _validate_expense(group.members, paid_by, participants)
    expense.description = description.strip()
    expense.amount = amount
    expense.paid_by = paid_by
    expense.participants = list(dict.fromkeys(participants))
    return expenses.save(db, expense)


def delete_expense(db: Session, *, expense_id: int, user_id: int) -> None:
    expense = expenses.get(db, expense_id)
    if expense is None or groups.get_accessible(db, expense.group_id, user_id) is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    expenses.delete(db, expense)


def _validate_expense(
    members: list[str],
    paid_by: str,
    participants: list[str],
) -> None:
    if paid_by not in members:
        raise HTTPException(status_code=422, detail="Payer must be a member of the group.")
    cleaned_participants = list(dict.fromkeys(participants))
    if not cleaned_participants or any(member not in members for member in cleaned_participants):
        raise HTTPException(status_code=422, detail="Participants must be group members.")
