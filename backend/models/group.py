from sqlalchemy import Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    size: Mapped[int] = mapped_column(Integer, nullable=False)
    max_lessons_per_day: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    required_lessons: Mapped[dict] = mapped_column(JSON, nullable=False)

    schedule_entries = relationship("ScheduleEntry", back_populates="group")

