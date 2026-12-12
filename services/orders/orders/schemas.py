"""Входные и выходные данные API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class OrderCreate(BaseModel):
    account_id: PositiveInt
    item: str = Field(min_length=1, max_length=120, pattern=r"\S")
    quantity: PositiveInt
    delivery_note: str | None = Field(default=None, max_length=200)


class OrderRead(OrderCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
