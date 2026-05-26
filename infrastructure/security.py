import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from domain.errors import AuthError


def hash_password(plaintext: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plaintext.encode("utf-8"), salt).decode("utf-8")


def verify_password(plaintext: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plaintext.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def _secret() -> str:
    return os.getenv("JWT_SECRET", "dev-secret-please-change")


def _algorithm() -> str:
    return os.getenv("JWT_ALGORITHM", "HS256")


def _ttl_minutes() -> int:
    return int(os.getenv("JWT_TTL_MINUTES", "60"))


def encode_access_token(user_id: int) -> str:
    now = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=_ttl_minutes())).timestamp()),
    }
    return jwt.encode(payload, _secret(), algorithm=_algorithm())


def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(token, _secret(), algorithms=[_algorithm()])
    except jwt.ExpiredSignatureError as exc:
        raise AuthError("Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthError("Invalid token") from exc

    sub = payload.get("sub")
    if sub is None:
        raise AuthError("Invalid token payload")
    try:
        return int(sub)
    except (TypeError, ValueError) as exc:
        raise AuthError("Invalid token subject") from exc
