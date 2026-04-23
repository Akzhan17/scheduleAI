from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.schemas import GroupCreate, GroupRead, GroupUpdate
from db.session import get_db
from services.group_service import create_group, delete_group, list_groups, update_group

router = APIRouter()


@router.get("", response_model=list[GroupRead])
def get_groups(db: Session = Depends(get_db)):
    return list_groups(db)


@router.post("", response_model=GroupRead, status_code=status.HTTP_201_CREATED)
def create_group_endpoint(payload: GroupCreate, db: Session = Depends(get_db)):
    return create_group(db, payload)


@router.put("/{group_id}", response_model=GroupRead)
def update_group_endpoint(group_id: int, payload: GroupUpdate, db: Session = Depends(get_db)):
    return update_group(db, group_id, payload)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group_endpoint(group_id: int, db: Session = Depends(get_db)):
    delete_group(db, group_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

