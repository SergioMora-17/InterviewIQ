from datetime import datetime
from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict


T = TypeVar("T")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampedSchema(ORMModel):
    id: UUID
    created_at: datetime
    updated_at: datetime


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: T


class ListResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: list[T]
    total: int
