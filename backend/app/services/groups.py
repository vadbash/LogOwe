from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Group
from app.repositories import groups


def create_group(db: Session, *, name: str, members: list[str]) -> Group:
    cleaned_name = name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=422, detail="A group must have a name.")
    cleaned_members = list(dict.fromkeys(member.strip() for member in members if member.strip()))
    if not cleaned_members:
        raise HTTPException(
            status_code=422,
            detail="A group must have at least one named member.",
        )
    return groups.create(db, name=cleaned_name, members=cleaned_members)
