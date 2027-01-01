from datetime import datetime, timedelta, timezone
from hashlib import sha256
import secrets

from fastapi import HTTPException, status
from pwdlib import PasswordHash
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import AuthSession, Group, User
from app.repositories import auth_sessions, users

SESSION_DURATION = timedelta(days=14)
password_hash = PasswordHash.recommended()


def _token_digest(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()


def _new_session(db: Session, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    db.add(
        AuthSession(
            token_hash=_token_digest(token),
            user_id=user_id,
            expires_at=datetime.now(timezone.utc) + SESSION_DURATION,
        )
    )
    return token


def register(db: Session, *, username: str, password: str) -> tuple[User, str]:
    normalized_username = username.strip().casefold()
    existing_users = db.scalar(select(func.count()).select_from(User)) or 0
    user = User(
        username=normalized_username,
        password_hash=password_hash.hash(password),
    )
    db.add(user)
    try:
        db.flush()
        if existing_users == 0:
            db.execute(
                update(Group)
                .where(Group.owner_id.is_(None))
                .values(owner_id=user.id)
            )
        token = _new_session(db, user.id)
        db.commit()
        db.refresh(user)
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That username is already taken.",
        ) from error
    return user, token


def login(db: Session, *, username: str, password: str) -> tuple[User, str]:
    user = users.get_by_username(db, username.strip().casefold())
    if user is None or not password_hash.verify(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )
    token = _new_session(db, user.id)
    db.commit()
    return user, token


def get_user_for_token(db: Session, token: str) -> User:
    session = auth_sessions.get(db, _token_digest(token))
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in.",
        )
    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        auth_sessions.delete(db, session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your session expired. Please log in again.",
        )
    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Please log in.",
        )
    return user


def logout(db: Session, token: str | None) -> None:
    if token is None:
        return
    session = auth_sessions.get(db, _token_digest(token))
    if session is not None:
        auth_sessions.delete(db, session)
        db.commit()
