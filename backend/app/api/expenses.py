from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories.expenses import list_for_group
from app.schemas.expense import ExpenseCreate, ExpenseRead
from app.services.expenses import create_expense

router = APIRouter(prefix="/api/expenses", tags=["expenses"])


@router.post("", response_model=ExpenseRead, status_code=201)
def post_expense(payload: ExpenseCreate, db: Session = Depends(get_db)) -> ExpenseRead:
    return create_expense(db, **payload.model_dump())


@router.get("/group/{group_id}", response_model=list[ExpenseRead])
def get_group_expenses(
    group_id: int, db: Session = Depends(get_db)
) -> list[ExpenseRead]:
    return list_for_group(db, group_id)
