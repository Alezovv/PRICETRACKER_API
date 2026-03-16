from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models import TrackedAsset, User
from app.providers.coingecko import CoinGeckoClient, CoinGeckoError
from app.schemas import TrackerCreate, TrackerOut, TrackerPatch

router = APIRouter(prefix="/trackers", tags=["trackers"])


async def get_user_or_404(db: AsyncSession, user_id: uuid.UUID) -> User:
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    return user


@router.post("", response_model=TrackerOut, status_code=status.HTTP_201_CREATED)
async def create_tracker(
    user_id: uuid.UUID = Query(..., description="Owner user id"),
    payload: TrackerCreate = ...,
    db: AsyncSession = Depends(get_db),
) -> TrackedAsset:
    await get_user_or_404(db, user_id)

    cg = CoinGeckoClient()
    try:
        last_price = await cg.get_price(payload.external_id, payload.currency)
    except CoinGeckoError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"unable to fetch price: {e}",
        ) from e

    tracker = TrackedAsset(
        user_id=user_id,
        source="coingecko",
        external_id=payload.external_id.strip(),
        currency=payload.currency.strip().lower(),
        target_price=payload.target_price,
        last_price=last_price,
        is_active=True,
    )
    db.add(tracker)
    await db.commit()
    await db.refresh(tracker)
    return tracker


@router.get("", response_model=list[TrackerOut])
async def list_trackers(
    user_id: uuid.UUID = Query(..., description="Owner user id"),
    db: AsyncSession = Depends(get_db),
) -> list[TrackedAsset]:
    await get_user_or_404(db, user_id)
    rows = await db.scalars(select(TrackedAsset).where(TrackedAsset.user_id == user_id))
    return list(rows.all())


@router.get("/{tracker_id}", response_model=TrackerOut)
async def get_tracker(tracker_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> TrackedAsset:
    tracker = await db.get(TrackedAsset, tracker_id)
    if tracker is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="tracker not found")
    return tracker


@router.patch("/{tracker_id}", response_model=TrackerOut)
async def patch_tracker(
    tracker_id: uuid.UUID, payload: TrackerPatch, db: AsyncSession = Depends(get_db)
) -> TrackedAsset:
    tracker = await db.get(TrackedAsset, tracker_id)
    if tracker is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="tracker not found")

    if payload.target_price is not None:
        tracker.target_price = payload.target_price
    if payload.is_active is not None:
        tracker.is_active = payload.is_active

    await db.commit()
    await db.refresh(tracker)
    return tracker


@router.delete("/{tracker_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tracker(tracker_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> None:
    tracker = await db.get(TrackedAsset, tracker_id)
    if tracker is None:
        return
    await db.delete(tracker)
    await db.commit()
    return None

