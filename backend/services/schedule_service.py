from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.schemas import (
    DaySchedule,
    GroupSchedule,
    ScheduleEntryRead,
    ScheduleGenerationResponse,
    WeeklyScheduleResponse,
)
from models.group import Group
from models.room import Room
from models.schedule import ScheduleEntry
from models.teacher import Teacher
from scheduler_engine.engine import SchedulerInput, SchedulerLesson, solve_schedule

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def build_schedule_payload(entries: list[ScheduleEntry]) -> WeeklyScheduleResponse:
    grouped: dict[int, GroupSchedule] = {}

    for entry in sorted(entries, key=lambda item: (item.group_id, item.day_index, item.slot_index)):
        if entry.group_id not in grouped:
            grouped[entry.group_id] = GroupSchedule(
                group_id=entry.group_id,
                group_name=entry.group.name,
                days=[],
            )

        group_schedule = grouped[entry.group_id]
        if not group_schedule.days or group_schedule.days[-1].day_index != entry.day_index:
            group_schedule.days.append(
                DaySchedule(
                    day_index=entry.day_index,
                    day_name=DAY_NAMES[entry.day_index],
                    lessons=[],
                )
            )

        group_schedule.days[-1].lessons.append(
            ScheduleEntryRead(
                id=entry.id,
                day_index=entry.day_index,
                day_name=DAY_NAMES[entry.day_index],
                slot_index=entry.slot_index,
                subject=entry.subject,
                group_id=entry.group_id,
                group_name=entry.group.name,
                teacher_id=entry.teacher_id,
                teacher_name=entry.teacher.name,
                room_id=entry.room_id,
                room_name=entry.room.name,
            )
        )

    return WeeklyScheduleResponse(
        generated_at=datetime.now(timezone.utc),
        total_entries=len(entries),
        groups=list(grouped.values()),
    )


def get_all_schedule(db: Session) -> WeeklyScheduleResponse:
    entries = list(
        db.scalars(
            select(ScheduleEntry)
            .options(
                joinedload(ScheduleEntry.group),
                joinedload(ScheduleEntry.teacher),
                joinedload(ScheduleEntry.room),
            )
            .order_by(ScheduleEntry.group_id, ScheduleEntry.day_index, ScheduleEntry.slot_index)
        ).all()
    )
    return build_schedule_payload(entries)


def get_group_schedule(db: Session, group_id: int) -> GroupSchedule:
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found.")

    payload = get_all_schedule(db)
    for group_schedule in payload.groups:
        if group_schedule.group_id == group_id:
            return group_schedule

    return GroupSchedule(group_id=group.id, group_name=group.name, days=[])


def _build_lessons(groups: list[Group], teachers: list[Teacher], rooms: list[Room]) -> list[SchedulerLesson]:
    lessons: list[SchedulerLesson] = []
    teachers_by_subject: dict[str, list[Teacher]] = {}
    for teacher in teachers:
        teachers_by_subject.setdefault(teacher.subject.strip().lower(), []).append(teacher)

    for group in groups:
        for subject, count in group.required_lessons.items():
            matching_teachers = teachers_by_subject.get(subject.strip().lower(), [])
            if not matching_teachers:
                raise HTTPException(
                    status_code=400,
                    detail=f"No teacher available for subject '{subject}' required by group '{group.name}'.",
                )

            candidate_rooms = [room for room in rooms if room.capacity >= group.size]
            if not candidate_rooms:
                raise HTTPException(
                    status_code=400,
                    detail=f"No room fits group '{group.name}' with size {group.size}.",
                )

            for _ in range(count):
                lessons.append(
                    SchedulerLesson(
                        group_id=group.id,
                        subject=subject,
                        candidate_teacher_ids=[teacher.id for teacher in matching_teachers],
                        candidate_room_ids=[room.id for room in candidate_rooms],
                    )
                )
    return lessons


def generate_schedule(db: Session) -> ScheduleGenerationResponse:
    settings = get_settings()
    teachers = list(db.scalars(select(Teacher).order_by(Teacher.id)).all())
    groups = list(db.scalars(select(Group).order_by(Group.id)).all())
    rooms = list(db.scalars(select(Room).order_by(Room.id)).all())

    if not teachers:
        raise HTTPException(status_code=400, detail="Add at least one teacher before generating.")
    if not groups:
        raise HTTPException(status_code=400, detail="Add at least one group before generating.")
    if not rooms:
        raise HTTPException(status_code=400, detail="Add at least one room before generating.")

    lessons = _build_lessons(groups, teachers, rooms)
    teacher_limits = {teacher.id: teacher.max_lessons_per_day for teacher in teachers}
    group_limits = {group.id: group.max_lessons_per_day for group in groups}

    result = solve_schedule(
        SchedulerInput(
            lessons=lessons,
            teacher_limits=teacher_limits,
            group_limits=group_limits,
            slots_per_day=settings.default_slots_per_day,
            working_days=settings.default_working_days,
        )
    )

    db.execute(delete(ScheduleEntry))
    db.commit()

    teacher_lookup = {teacher.id: teacher for teacher in teachers}
    room_lookup = {room.id: room for room in rooms}
    group_lookup = {group.id: group for group in groups}

    created_entries: list[ScheduleEntry] = []
    for item in result:
        created_entries.append(
            ScheduleEntry(
                day_index=item["day_index"],
                slot_index=item["slot_index"],
                subject=item["subject"],
                group_id=item["group_id"],
                teacher_id=item["teacher_id"],
                room_id=item["room_id"],
            )
        )

    db.add_all(created_entries)
    db.commit()

    for entry in created_entries:
        entry.group = group_lookup[entry.group_id]
        entry.teacher = teacher_lookup[entry.teacher_id]
        entry.room = room_lookup[entry.room_id]

    payload = build_schedule_payload(created_entries)
    return ScheduleGenerationResponse(
        message="Schedule generated successfully.",
        generated_at=payload.generated_at,
        total_entries=payload.total_entries,
        groups=payload.groups,
    )
