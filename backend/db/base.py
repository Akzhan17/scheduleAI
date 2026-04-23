from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import models so SQLAlchemy registers them before metadata.create_all.
from models import group, room, schedule, teacher  # noqa: E402,F401

