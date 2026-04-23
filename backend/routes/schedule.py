from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas import GroupSchedule, ScheduleGenerationResponse, WeeklyScheduleResponse
from db.session import get_db
from services.schedule_service import generate_schedule, get_all_schedule, get_group_schedule

router = APIRouter()


@router.post("/generate", response_model=ScheduleGenerationResponse)
def generate_schedule_endpoint(db: Session = Depends(get_db)):
    return generate_schedule(db)


@router.get("", response_model=WeeklyScheduleResponse)
def get_schedule_endpoint(db: Session = Depends(get_db)):
    return get_all_schedule(db)


@router.get("/{group_id}", response_model=GroupSchedule)
def get_schedule_by_group_endpoint(group_id: int, db: Session = Depends(get_db)):
    return get_group_schedule(db, group_id)

