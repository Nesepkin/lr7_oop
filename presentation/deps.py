from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from domain.entities import User
from domain.errors import AuthError
from infrastructure.db import get_session
from infrastructure.repositories import SqlAlchemyUserRepository
from infrastructure.security import decode_access_token


_bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Session:
    yield from get_session()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    session: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise AuthError("Missing or malformed Authorization header")
    user_id = decode_access_token(credentials.credentials)
    user = SqlAlchemyUserRepository(session).get_by_id(user_id)
    if user is None:
        raise AuthError("User not found")
    return user
