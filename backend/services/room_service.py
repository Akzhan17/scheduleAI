from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.schemas import RoomCreate, RoomUpdate
from models.room import Room


def list_rooms(db: Session) -> list[Room]:
    return list(db.scalars(select(Room).order_by(Room.name)).all())


def create_room(db: Session, payload: RoomCreate) -> Room:
    existing = db.scalar(select(Room).where(Room.name == payload.name))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Room with this name already exists.",
        )

    room = Room(**payload.model_dump())
    db.add(room)
    db.commit()
    db.refresh(room)
    return room


def get_room_or_404(db: Session, room_id: int) -> Room:
    room = db.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found.")
    return room


def update_room(db: Session, room_id: int, payload: RoomUpdate) -> Room:
    room = get_room_or_404(db, room_id)
    updates = payload.model_dump(exclude_unset=True)

    if "name" in updates:
        existing = db.scalar(select(Room).where(Room.name == updates["name"]))
        if existing and existing.id != room_id:
            raise HTTPException(status_code=409, detail="Room name already in use.")

    for field, value in updates.items():
        setattr(room, field, value)

    db.commit()
    db.refresh(room)
    return room


def delete_room(db: Session, room_id: int) -> None:
    room = get_room_or_404(db, room_id)
    if room.schedule_entries:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a room that is used in the generated schedule.",
        )
    db.delete(room)
    db.commit()

