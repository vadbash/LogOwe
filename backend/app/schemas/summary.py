from decimal import Decimal

from pydantic import BaseModel


class Balance(BaseModel):
    member: str
    amount: Decimal


class Settlement(BaseModel):
    payer: str
    recipient: str
    amount: Decimal


class GroupSummary(BaseModel):
    group_id: int
    balances: list[Balance]
    settlements: list[Settlement]
