import enum

from sqlalchemy import DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    class_id: Mapped[int | None] = mapped_column(ForeignKey("school_classes.id", ondelete="SET NULL"), nullable=True)
    gender: Mapped[Gender | None] = mapped_column(Enum(Gender), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="student_profile")
    school_class: Mapped["SchoolClass | None"] = relationship(back_populates="students")
    dorm_assignment: Mapped["DormAssignment | None"] = relationship(
        back_populates="student_profile", uselist=False, cascade="all, delete-orphan"
    )
    swap_requests: Mapped[list["SwapRequest"]] = relationship(
        back_populates="student_profile", cascade="all, delete-orphan"
    )
    repair_orders: Mapped[list["RepairOrder"]] = relationship(
        back_populates="student_profile", cascade="all, delete-orphan"
    )


from app.models.clazz import SchoolClass  # noqa: E402
from app.models.user import User  # noqa: E402
