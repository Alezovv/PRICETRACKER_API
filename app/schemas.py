from __future__ import annotations

import datetime as dt
import uuid

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr


class UserOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    created_at: dt.datetime


class TrackerCreate(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=200, description="CoinGecko coin id, e.g. 'bitcoin'")
    currency: str = Field(default="usd", min_length=2, max_length=10, description="e.g. 'usd'")
    target_price: float = Field(..., gt=0)


class TrackerPatch(BaseModel):
    target_price: float | None = Field(default=None, gt=0)
    is_active: bool | None = None


class TrackerOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    source: str
    external_id: str
    currency: str
    target_price: float
    last_price: float | None
    is_active: bool
    created_at: dt.datetime


class PricePointOut(BaseModel):
    timestamp: dt.datetime
    price: float

