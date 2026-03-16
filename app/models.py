import datetime as dt
import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    tracked_assets: Mapped[list["TrackedAsset"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class TrackedAsset(Base):
    __tablename__ = "tracked_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )

    source: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g. "coingecko"
    external_id: Mapped[str] = mapped_column(String(200), nullable=False)  # e.g. "bitcoin"
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="usd")  # "usd"

    target_price: Mapped[float] = mapped_column(Numeric(18, 8), nullable=False)
    last_price: Mapped[float | None] = mapped_column(Numeric(18, 8), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="tracked_assets")
    price_history: Mapped[list["PriceHistory"]] = relationship(
        back_populates="tracked_asset", cascade="all, delete-orphan"
    )


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tracked_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tracked_assets.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    timestamp: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    price: Mapped[float] = mapped_column(Numeric(18, 8), nullable=False)

    tracked_asset: Mapped[TrackedAsset] = relationship(back_populates="price_history")

