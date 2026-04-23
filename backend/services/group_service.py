from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schemas import GroupCreate, GroupUpdate
from models.group import Group


def list_groups(db: Session) -> list[Group]:
    return list(db.scalars(select(Group).order_by(Group.name)).all())


def create_group(db: Session, payload: GroupCreate) -> Group:
    existing = db.scalar(select(Group).where(Group.name == payload.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Group with this name already exists.",
        )

    group = Group(**payload.model_dump())
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


def get_group_or_404(db: Session, group_id: int) -> Group:
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Group not found.")
    return group


def update_group(db: Session, group_id: int, payload: GroupUpdate) -> Group:
    group = get_group_or_404(db, group_id)
    updates = payload.model_dump(exclude_unset=True)

    if "name" in updates:
        existing = db.scalar(select(Group).where(Group.name == updates["name"]))
        if existing and existing.id != group_id:
            raise HTTPException(status_code=409, detail="Group name already in use.")

    for field, value in updates.items():
        setattr(group, field, value)

    db.commit()
    db.refresh(group)
    return group


def delete_group(db: Session, group_id: int) -> None:
    group = get_group_or_404(db, group_id)
    if group.schedule_entries:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a group that is used in the generated schedule.",
        )
    db.delete(group)
    db.commit()

