from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Expense
from app.repositories import expenses, groups
from app.schemas.summary import Balance, GroupSummary
from app.schemas.currency import CurrencyCode
from app.services.debt_simplifier import simplify_debts


def create_expense(
    db: Session,
    *,
    group_id: int,
    description: str,
    amount: Decimal,
    paid_by: str,
    participants: list[str],
) -> Expense:
    group = groups.get(db, group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    if paid_by not in group.members:
        raise HTTPException(status_code=422, detail="Payer must be a member of the group.")
    cleaned_participants = list(dict.fromkeys(participants))
    if not cleaned_participants or any(member not in group.members for member in cleaned_participants):
        raise HTTPException(status_code=422, detail="Participants must be group members.")
    return expenses.create(
        db,
        group_id=group_id,
        description=description.strip(),
        amount=amount,
        paid_by=paid_by,
        participants=cleaned_participants,
    )


def summarize_group(db: Session, group_id: int) -> GroupSummary:
    group = groups.get(db, group_id)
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
