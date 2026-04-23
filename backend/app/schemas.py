from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _normalize_required_lessons(value: Dict[str, int]) -> Dict[str, int]:
    if not value:
        raise ValueError("required_lessons must contain at least one subject")
    sanitized = {}
    for subject, amount in value.items():
        clean_subject = subject.strip()
        if not clean_subject:
            raise ValueError("subject names in required_lessons must not be empty")
        if amount < 1:
            raise ValueError("lesson counts must be positive")
        sanitized[clean_subject] = amount
    return sanitized


class TeacherBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    subject: str = Field(min_length=2, max_length=120)
    max_lessons_per_day: int = Field(default=4, ge=1, le=8)


class TeacherCreate(TeacherBase):
    pass


class TeacherUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    subject: str | None = Field(default=None, min_length=2, max_length=120)
    max_lessons_per_day: int | None = Field(default=None, ge=1, le=8)


class TeacherRead(TeacherBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class GroupBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    size: int = Field(ge=1, le=300)
    max_lessons_per_day: int = Field(default=5, ge=1, le=8)
    required_lessons: Dict[str, int]

    @field_validator("required_lessons")
    @classmethod
    def validate_required_lessons(cls, value: Dict[str, int]) -> Dict[str, int]:
        return _normalize_required_lessons(value)


class GroupCreate(GroupBase):
    pass


class GroupUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    size: int | None = Field(default=None, ge=1, le=300)
    max_lessons_per_day: int | None = Field(default=None, ge=1, le=8)
    required_lessons: Dict[str, int] | None = None

    @field_validator("required_lessons")
    @classmethod
    def validate_optional_required_lessons(
        cls, value: Dict[str, int] | None
    ) -> Dict[str, int] | None:
        if value is None:
            return value
        return _normalize_required_lessons(value)


class GroupRead(GroupBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class RoomBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    capacity: int = Field(ge=1, le=500)


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    capacity: int | None = Field(default=None, ge=1, le=500)


class RoomRead(RoomBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ScheduleEntryRead(BaseModel):
    id: int
    day_index: int
    day_name: str
    slot_index: int
    subject: str
    group_id: int
    group_name: str
    teacher_id: int
    teacher_name: str
    room_id: int
    room_name: str

    model_config = ConfigDict(from_attributes=True)


class DaySchedule(BaseModel):
    day_index: int
    day_name: str
    lessons: List[ScheduleEntryRead]


class GroupSchedule(BaseModel):
    group_id: int
    group_name: str
    days: List[DaySchedule]


class WeeklyScheduleResponse(BaseModel):
    generated_at: datetime
    total_entries: int
    groups: List[GroupSchedule]


class ScheduleGenerationResponse(WeeklyScheduleResponse):
    message: str
