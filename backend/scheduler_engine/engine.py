from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException
from ortools.sat.python import cp_model


@dataclass
class SchedulerLesson:
    group_id: int
    subject: str
    candidate_teacher_ids: list[int]
    candidate_room_ids: list[int]


@dataclass
class SchedulerInput:
    lessons: list[SchedulerLesson]
    teacher_limits: dict[int, int]
    group_limits: dict[int, int]
    slots_per_day: int
    working_days: int


def solve_schedule(data: SchedulerInput) -> list[dict]:
    total_slots = data.slots_per_day * data.working_days
    model = cp_model.CpModel()

    assignment_vars: dict[tuple[int, int, int, int], cp_model.IntVar] = {}

    for lesson_index, lesson in enumerate(data.lessons):
        choices = []
        for teacher_id in lesson.candidate_teacher_ids:
            for room_id in lesson.candidate_room_ids:
                for slot in range(total_slots):
                    var = model.NewBoolVar(
                        f"lesson_{lesson_index}_teacher_{teacher_id}_room_{room_id}_slot_{slot}"
                    )
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)] = var
                    choices.append(var)
        model.AddExactlyOne(choices)

    for slot in range(total_slots):
        for teacher_id in data.teacher_limits:
            model.Add(
                sum(
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    for lesson_index, lesson in enumerate(data.lessons)
                    if teacher_id in lesson.candidate_teacher_ids
                    for room_id in lesson.candidate_room_ids
                )
                <= 1
            )

        for room_id in {
            room_id
            for lesson in data.lessons
            for room_id in lesson.candidate_room_ids
        }:
            model.Add(
                sum(
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    for lesson_index, lesson in enumerate(data.lessons)
                    if room_id in lesson.candidate_room_ids
                    for teacher_id in lesson.candidate_teacher_ids
                )
                <= 1
            )

        for group_id in data.group_limits:
            model.Add(
                sum(
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    for lesson_index, lesson in enumerate(data.lessons)
                    if lesson.group_id == group_id
                    for teacher_id in lesson.candidate_teacher_ids
                    for room_id in lesson.candidate_room_ids
                )
                <= 1
            )

    for day in range(data.working_days):
        day_slots = range(day * data.slots_per_day, (day + 1) * data.slots_per_day)
        for teacher_id, limit in data.teacher_limits.items():
            model.Add(
                sum(
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    for lesson_index, lesson in enumerate(data.lessons)
                    if teacher_id in lesson.candidate_teacher_ids
                    for room_id in lesson.candidate_room_ids
                    for slot in day_slots
                )
                <= limit
            )

        for group_id, limit in data.group_limits.items():
            model.Add(
                sum(
                    assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    for lesson_index, lesson in enumerate(data.lessons)
                    if lesson.group_id == group_id
                    for teacher_id in lesson.candidate_teacher_ids
                    for room_id in lesson.candidate_room_ids
                    for slot in day_slots
                )
                <= limit
            )

    objective_terms = []
    for lesson_index, lesson in enumerate(data.lessons):
        for teacher_id in lesson.candidate_teacher_ids:
            for room_id in lesson.candidate_room_ids:
                for slot in range(total_slots):
                    var = assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    slot_in_day = slot % data.slots_per_day
                    day_index = slot // data.slots_per_day
                    # Bias the solver toward earlier, more compact timetables with fewer gaps.
                    objective_terms.append(var * (slot_in_day * 10 + day_index))

    model.Minimize(sum(objective_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20
    solver.parameters.num_search_workers = 8
    status = solver.Solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise HTTPException(
            status_code=400,
            detail="Unable to generate a valid schedule with the current constraints.",
        )

    schedule = []
    for lesson_index, lesson in enumerate(data.lessons):
        for teacher_id in lesson.candidate_teacher_ids:
            for room_id in lesson.candidate_room_ids:
                for slot in range(total_slots):
                    var = assignment_vars[(lesson_index, teacher_id, room_id, slot)]
                    if solver.Value(var):
                        schedule.append(
                            {
                                "group_id": lesson.group_id,
                                "subject": lesson.subject,
                                "teacher_id": teacher_id,
                                "room_id": room_id,
                                "day_index": slot // data.slots_per_day,
                                "slot_index": slot % data.slots_per_day,
                            }
                        )
                        break
                else:
                    continue
                break
            else:
                continue
            break

    return sorted(schedule, key=lambda item: (item["group_id"], item["day_index"], item["slot_index"]))
