from pydantic import BaseModel, Field
from datetime import date


class CheckInCreate(BaseModel):
    user_id: int
    date: date
    sleep_hours: float = Field(ge=0, le=24)
    study_hours: float = Field(ge=0, le=24)
    screen_time_hours: float = Field(ge=0, le=24)
    mood_score: int = Field(ge=1, le=5)


class PredictInput(BaseModel):
    sleep_hours: float = Field(ge=0, le=24)
    study_hours: float = Field(ge=0, le=24)
    screen_time_hours: float = Field(ge=0, le=24)
    mood_score: int | None = Field(default=None, ge=1, le=5)


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
