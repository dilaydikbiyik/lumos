from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.database import Base


class DevicePushToken(Base):
    """
    One native mobile device's push registration token (APNs on iOS, FCM on Android).

    Mirrors PushSubscription's lifecycle without overloading Web Push URL
    validation: unique per token, retired via `failed_at` when APNs/FCM
    reports the token unregistered, and rate-capped per user via
    `last_notified_at`.
    """
    __tablename__ = "device_push_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    platform: Mapped[str] = mapped_column(String(16), nullable=False)  # "ios" | "android"
    token: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    lang: Mapped[str] = mapped_column(String(8), default="tr", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    failed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_notified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
