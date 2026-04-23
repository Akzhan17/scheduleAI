from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schemas import TeacherCreate, TeacherUpdate
from models.teacher import Teacher


def list_teachers(db: Session) -> list[Teacher]:
    return list(db.scalars(select(Teacher).order_by(Teacher.name)).all())


def create_teacher(db: Session, payload: TeacherCreate) -> Teacher:
    existing = db.scalar(select(Teacher).where(Teacher.name == payload.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Teacher with this name already exists.",
        )

    teacher = Teacher(**payload.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


def get_teacher_or_404(db: Session, teacher_id: int) -> Teacher:
    teacher = db.get(Teacher, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found.")
    return teacher


def update_teacher(db: Session, teacher_id: int, payload: TeacherUpdate) -> Teacher:
    teacher = get_teacher_or_404(db, teacher_id)
    updates = payload.model_dump(exclude_unset=True)

    if "name" in updates:
        existing = db.scalar(select(Teacher).where(Teacher.name == updates["name"]))
        if existing and existing.id != teacher_id:
            raise HTTPException(status_code=409, detail="Teacher name already in use.")

    for field, value in updates.items():
        setattr(teacher, field, value)

    db.commit()
    db.refresh(teacher)
    return teacher


def delete_teacher(db: Session, teacher_id: int) -> None:
    teacher = get_teacher_or_404(db, teacher_id)
    if teacher.schedule_entries:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a teacher that is used in the generated schedule.",
        )
    db.delete(teacher)
    db.commit()

