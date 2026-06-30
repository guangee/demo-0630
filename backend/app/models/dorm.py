import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RoomGenderLimit(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = (UniqueConstraint("building_id", "room_no", name="uq_building_room"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    building_id: Mapped[int] = mapped_column(ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False)
    floor: Mapped[int] = mapped_column(Integer, nullable=False)
    room_no: Mapped[str] = mapped_column(String(20), nullable=False)
    bed_count: Mapped[int] = mapped_column(Integer, nullable=False, default=4)
    gender_limit: Mapped[RoomGenderLimit] = mapped_column(Enum(RoomGenderLimit), nullable=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    building: Mapped["Building"] = relationship(back_populates="rooms")
    assignments: Mapped[list["DormAssignment"]] = relationship(back_populates="room", cascade="all, delete-orphan")


class DormAssignment(Base):
    __tablename__ = "dorm_assignments"
    __table_args__ = (UniqueConstraint("room_id", "bed_no", name="uq_room_bed"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    student_profile_id: Mapped[int] = mapped_column(
        ForeignKey("student_profiles.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    bed_no: Mapped[int] = mapped_column(Integer, nullable=False)
    assigned_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    student_profile: Mapped["StudentProfile"] = relationship(back_populates="dorm_assignment")
    room: Mapped["Room"] = relationship(back_populates="assignments")
