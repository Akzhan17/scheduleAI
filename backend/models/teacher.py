from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.base import Base


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    subject: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    max_lessons_per_day: Mapped[int] = mapped_column(Integer, default=4, nullable=False)

    schedule_entries = relationship("ScheduleEntry", back_populates="teacher")

