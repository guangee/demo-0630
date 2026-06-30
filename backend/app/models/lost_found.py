"""失物招领模型。"""

import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class LostFoundType(str, enum.Enum):
    LOST = "lost"
    FOUND = "found"


class LostFoundStatus(str, enum.Enum):
    ACTIVE = "active"
    CLAIMED = "claimed"
    OFFLINE = "offline"


class LostFound(Base):
    __tablename__ = "lost_found_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    item_type: Mapped[LostFoundType] = mapped_column(Enum(LostFoundType), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    event_time: Mapped[DateTime] = mapped_column(DateTime(timezone=True), nullable=False)
    contact: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[LostFoundStatus] = mapped_column(
        Enum(LostFoundStatus), default=LostFoundStatus.ACTIVE, nullable=False, index=True
    )
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    created_by: Mapped["User | None"] = relationship()
