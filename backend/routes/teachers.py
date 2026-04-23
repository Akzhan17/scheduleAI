from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.schemas import TeacherCreate, TeacherRead, TeacherUpdate
from db.session import get_db
from services.teacher_service import (
    create_teacher,
    delete_teacher,
    list_teachers,
    update_teacher,
)

router = APIRouter()


@router.get("", response_model=list[TeacherRead])
def get_teachers(db: Session = Depends(get_db)):
    return list_teachers(db)


@router.post("", response_model=TeacherRead, status_code=status.HTTP_201_CREATED)
def create_teacher_endpoint(payload: TeacherCreate, db: Session = Depends(get_db)):
    return create_teacher(db, payload)


@router.put("/{teacher_id}", response_model=TeacherRead)
def update_teacher_endpoint(
    teacher_id: int, payload: TeacherUpdate, db: Session = Depends(get_db)
):
    return update_teacher(db, teacher_id, payload)


@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher_endpoint(teacher_id: int, db: Session = Depends(get_db)):
    delete_teacher(db, teacher_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

