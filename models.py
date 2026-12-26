from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date, DateTime, func
from database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)


class CheckIn(Base):
    __tablename__ = "checkins"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(Date, nullable=False)
    sleep_hours = Column(Float, nullable=False)
    study_hours = Column(Float, nullable=False)
    screen_time_hours = Column(Float, nullable=False)
    mood_score = Column(Integer, nullable=False)
    stress_level = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
