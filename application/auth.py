from dataclasses import dataclass
from datetime import datetime, timezone

from domain.entities import User
from domain.errors import AuthError, ConflictError
from domain.repositories import UserRepository
from infrastructure.security import encode_access_token, hash_password, verify_password


@dataclass
class TokenResult:
    access_token: str
    user: User


class AuthUseCases:
    def __init__(self, users: UserRepository):
        self._users = users

    def register(self, email: str, password: str) -> TokenResult:
        if self._users.get_by_email(email) is not None:
            raise ConflictError("User with this email already exists")
        user = User(
            id=None,
            email=email,
            password_hash=hash_password(password),
            created_at=datetime.now(tz=timezone.utc),
        )
        persisted = self._users.add(user)
        return TokenResult(access_token=encode_access_token(persisted.id), user=persisted)

    def login(self, email: str, password: str) -> TokenResult:
        user = self._users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise AuthError("Invalid email or password")
        return TokenResult(access_token=encode_access_token(user.id), user=user)
