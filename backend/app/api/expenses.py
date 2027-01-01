from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.database import get_db
from app.models import User
from app.repositories import groups
from app.repositories.expenses import list_for_group
from app.schemas.expense import ExpenseCreate, ExpenseRead, ExpenseUpdate
from app.services.expenses import create_expense, delete_expense, update_expense

router = APIRouter(prefix="/api/expenses", tags=["expenses"])


@router.post("", response_model=ExpenseRead, status_code=201)
def post_expense(
    payload: ExpenseCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ExpenseRead:
    return create_expense(db, **payload.model_dump(), user_id=user.id)


@router.get("/group/{group_id}", response_model=list[ExpenseRead])
def get_group_expenses(
    group_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[ExpenseRead]:
    if groups.get_accessible(db, group_id, user.id) is None:
        raise HTTPException(status_code=404, detail="Group not found.")
    return list_for_group(db, group_id)


@router.patch("/{expense_id}", response_model=ExpenseRead)
def patch_expense(
    expense_id: int,
    payload: ExpenseUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ExpenseRead:
    return update_expense(
        db,
        expense_id=expense_id,
        user_id=user.id,
        **payload.model_dump(),
    )


@router.delete("/{expense_id}")
def remove_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, str]:
    delete_expense(db, expense_id=expense_id, user_id=user.id)
    return {"message": "Expense deleted."}
