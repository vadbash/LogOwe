from pydantic import BaseModel, Field

from app.schemas.auth import UserRead


class InviteRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_]+$")


class ParticipantRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class GroupAccessRead(BaseModel):
    owner: UserRead
    collaborators: list[UserRead]
