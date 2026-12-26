import requests
import numpy as np
from datetime import date, timedelta
from database import SessionLocal
import models

db = SessionLocal()
user = db.query(models.User).filter(models.User.email == "demo@example.com").first()
if user is None:
    user = models.User(name="Demo User", email="demo@example.com")
    db.add(user)
    db.commit()
    db.refresh(user)
user_id = user.id
db.close()

rng = np.random.default_rng(3)
saved = 0
skipped = 0
for i in range(13, -1, -1):
    day = date.today() - timedelta(days=i)
    sleep = float(np.clip(rng.normal(6.5, 1.3), 3.5, 9).round(1))
    study = float(np.clip(rng.normal(5, 2), 0, 11).round(1))
    screen = float(np.clip(rng.normal(6.5, 2.2) + (7 - sleep) * 0.4, 1, 14).round(1))
    mood = int(np.clip(round(3 + 0.5 * (sleep - 6.5) - 0.15 * (screen - 6.5) + rng.normal(0, 0.7)), 1, 5))
    r = requests.post("http://127.0.0.1:8000/checkins/", json={
        "user_id": user_id, "date": str(day), "sleep_hours": sleep,
        "study_hours": study, "screen_time_hours": screen, "mood_score": mood,
    })
    if r.status_code == 200:
        saved += 1
    elif r.status_code == 409:
        skipped += 1
    else:
        print("Error", r.status_code, r.text)

print(f"Demo user id: {user_id} | saved {saved} | skipped {skipped}")
