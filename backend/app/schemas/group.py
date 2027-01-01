from pydantic import BaseModel, ConfigDict, Field

from app.schemas.currency import CurrencyCode


class GroupCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    members: list[str] = Field(min_length=1)
    currency: CurrencyCode = CurrencyCode.USD


class GroupRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    members: list[str]
    currency: CurrencyCode
