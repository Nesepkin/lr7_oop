from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    code: int = 200
    message: str = "ok"
    data: T


class StatusResponse(BaseModel):
    code: int
    message: str
