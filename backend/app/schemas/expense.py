from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    group_id: int
    description: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    paid_by: str = Field(min_length=1, max_length=120)
    participants: list[str] = Field(min_length=1)


class ExpenseUpdate(BaseModel):
    description: str = Field(min_length=1, max_length=200)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    paid_by: str = Field(min_length=1, max_length=120)
    participants: list[str] = Field(min_length=1)


class ExpenseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    group_id: int
    description: str
    amount: Decimal
    paid_by: str
    participants: list[str]
