from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import joblib
import pandas as pd

from database import SessionLocal
import models
import schemas
from scoring import stress_score, stress_label
from recommendations import get_recommendations

app = FastAPI()

stress_model = joblib.load("models/stress_model.joblib")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def predict_level(sleep, study, screen):
    row = pd.DataFrame([{"Sleep_Hours": sleep, "Study_Hours": study, "Screen_Time": screen}])
    level = str(stress_model.predict(row)[0])
    probs = stress_model.predict_proba(row)[0]
    return level, {str(c): round(float(p), 2) for c, p in zip(stress_model.classes_, probs)}


@app.get("/")
def read_root():
    return {"message": "StressPet API is running"}


@app.post("/users/")
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    new_user = models.User(name=user.name, email=user.email)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id": new_user.id, "name": new_user.name, "email": new_user.email}


@app.post("/checkins/")
def create_checkin(checkin: schemas.CheckInCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == checkin.user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    existing = db.query(models.CheckIn).filter(
        models.CheckIn.user_id == checkin.user_id,
        models.CheckIn.date == checkin.date,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Check-in for this date already exists")

    level, _ = predict_level(checkin.sleep_hours, checkin.study_hours, checkin.screen_time_hours)

    new_checkin = models.CheckIn(
        user_id=checkin.user_id,
        date=checkin.date,
        sleep_hours=checkin.sleep_hours,
        study_hours=checkin.study_hours,
        screen_time_hours=checkin.screen_time_hours,
        mood_score=checkin.mood_score,
        stress_level=level,
    )
    db.add(new_checkin)
    db.commit()
    db.refresh(new_checkin)
    return new_checkin


@app.get("/checkins/")
def get_checkins(db: Session = Depends(get_db)):
    return db.query(models.CheckIn).all()


@app.get("/history/{user_id}")
def get_history(user_id: int, limit: int = Query(30, ge=1, le=365), db: Session = Depends(get_db)):
    rows = (
        db.query(models.CheckIn)
        .filter(models.CheckIn.user_id == user_id)
        .order_by(models.CheckIn.date.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "date": r.date,
            "sleep_hours": r.sleep_hours,
            "study_hours": r.study_hours,
            "screen_time_hours": r.screen_time_hours,
            "mood_score": r.mood_score,
            "stress_level": r.stress_level,
            "saved_at": r.created_at,
        }
        for r in rows
    ]


@app.get("/insights/{user_id}")
def get_insights(user_id: int, db: Session = Depends(get_db)):
    rows = (
        db.query(models.CheckIn)
        .filter(models.CheckIn.user_id == user_id)
        .order_by(models.CheckIn.date.desc())
        .limit(7)
        .all()
    )
    if not rows:
        raise HTTPException(status_code=404, detail="No check-ins for this user")

    df = pd.DataFrame([
        {
            "date": r.date,
            "sleep": r.sleep_hours,
            "study": r.study_hours,
            "screen": r.screen_time_hours,
            "mood": r.mood_score,
            "level": r.stress_level,
        }
        for r in rows
    ])
    return {
        "days_used": len(df),
        "from": str(df["date"].min()),
        "to": str(df["date"].max()),
        "average_sleep_hours": round(float(df["sleep"].mean()), 1),
        "average_study_hours": round(float(df["study"].mean()), 1),
        "average_screen_time_hours": round(float(df["screen"].mean()), 1),
        "average_mood": round(float(df["mood"].mean()), 1),
        "stress_level_counts": df["level"].dropna().value_counts().to_dict(),
        "note": "Based on your most recent check-ins. Habit patterns only, not medical advice.",
    }


@app.get("/users/{user_id}/latest-summary")
def latest_summary(user_id: int, db: Session = Depends(get_db)):
    checkin = (
        db.query(models.CheckIn)
        .filter(models.CheckIn.user_id == user_id)
        .order_by(models.CheckIn.date.desc())
        .first()
    )
    if checkin is None:
        raise HTTPException(status_code=404, detail="No check-ins for this user")

    row = {
        "sleep_hours": checkin.sleep_hours,
        "study_hours": checkin.study_hours,
        "screen_time_hours": checkin.screen_time_hours,
    }
    score = stress_score(row)
    return {
        "date": checkin.date,
        "stress_score": score,
        "stress_label": stress_label(score),
        "note": "Habit-based indicator only. Not medical advice.",
    }


@app.post("/predict")
def predict(data: schemas.PredictInput):
    level, probabilities = predict_level(data.sleep_hours, data.study_hours, data.screen_time_hours)
    advice = get_recommendations(
        data.sleep_hours, data.study_hours, data.screen_time_hours, data.mood_score, level
    )
    return {
        "stress_level": level,
        "probabilities": probabilities,
        "pet_mood": advice["pet_mood"],
        "pet_message": advice["pet_message"],
        "recommendations": advice["tips"],
        "note": "Pattern-based estimate from a public student survey. Not medical advice.",
    }
