from decimal import Decimal

from pydantic import BaseModel

from app.schemas.currency import CurrencyCode


class Balance(BaseModel):
    member: str
    amount: Decimal


class Settlement(BaseModel):
    payer: str
    recipient: str
    amount: Decimal


class GroupSummary(BaseModel):
    group_id: int
    currency: CurrencyCode
    balances: list[Balance]
    settlements: list[Settlement]
