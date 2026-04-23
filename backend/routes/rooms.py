from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.schemas import RoomCreate, RoomRead, RoomUpdate
from db.session import get_db
from services.room_service import create_room, delete_room, list_rooms, update_room

router = APIRouter()


@router.get("", response_model=list[RoomRead])
def get_rooms(db: Session = Depends(get_db)):
    return list_rooms(db)


@router.post("", response_model=RoomRead, status_code=status.HTTP_201_CREATED)
def create_room_endpoint(payload: RoomCreate, db: Session = Depends(get_db)):
    return create_room(db, payload)


@router.put("/{room_id}", response_model=RoomRead)
def update_room_endpoint(room_id: int, payload: RoomUpdate, db: Session = Depends(get_db)):
    return update_room(db, room_id, payload)


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room_endpoint(room_id: int, db: Session = Depends(get_db)):
    delete_room(db, room_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

