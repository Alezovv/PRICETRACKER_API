from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import PriceHistory, TrackedAsset
from app.schemas import PricePointOut

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/price-history/{tracker_id}", response_model=list[PricePointOut])
async def price_history(tracker_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> list[dict]:
    tracker = await db.get(TrackedAsset, tracker_id)
    if tracker is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="tracker not found")

    rows = await db.execute(
        select(PriceHistory.timestamp, PriceHistory.price)
        .where(PriceHistory.tracked_asset_id == tracker_id)
        .order_by(PriceHistory.timestamp.asc())
        .limit(5000)
    )
    return [{"timestamp": ts, "price": float(price)} for (ts, price) in rows.all()]

