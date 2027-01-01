from sqlalchemy.orm import Session

from app.models import AuthSession


def get(db: Session, token_hash: str) -> AuthSession | None:
    return db.get(AuthSession, token_hash)


def delete(db: Session, session: AuthSession) -> None:
    db.delete(session)
