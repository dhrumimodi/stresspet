LEVELS = {"Low", "Medium", "High"}


def make_user(client, name="Asha", email="asha@example.com"):
    r = client.post("/users/", json={"name": name, "email": email})
    assert r.status_code == 200
    return r.json()["id"]


def checkin(user_id, day="2026-12-01", sleep=7, study=3, screen=4, mood=3):
    return {"user_id": user_id, "date": day, "sleep_hours": sleep, "study_hours": study,
            "screen_time_hours": screen, "mood_score": mood}


def good_predict_body(**changes):
    body = {"sleep_hours": 6.5, "study_hours": 4, "screen_time_hours": 7, "mood_score": 3}
    body.update(changes)
    return body


# ---------- basics and users ----------
def test_root_is_running(client):
    assert client.get("/").status_code == 200


def test_create_user_ok(client):
    r = client.post("/users/", json={"name": "Asha", "email": "asha@example.com"})
    assert r.status_code == 200
    assert r.json()["email"] == "asha@example.com"


def test_duplicate_email_is_rejected(client):
    make_user(client)
    r = client.post("/users/", json={"name": "Other", "email": "asha@example.com"})
    assert r.status_code == 409


def test_bad_email_and_empty_name_are_rejected(client):
    assert client.post("/users/", json={"name": "Ravi", "email": "abc"}).status_code == 422
    assert client.post("/users/", json={"name": "", "email": "r@example.com"}).status_code == 422


# ---------- saving check-ins ----------
def test_checkin_is_saved_with_a_prediction(client):
    uid = make_user(client)
    r = client.post("/checkins/", json=checkin(uid))
    assert r.status_code == 200
    body = r.json()
    assert body["stress_level"] in LEVELS
    assert body["created_at"] is not None


def test_checkin_for_unknown_user_returns_404(client):
    assert client.post("/checkins/", json=checkin(999)).status_code == 404


def test_one_checkin_per_user_per_day(client):
    a = make_user(client, "A", "a@example.com")
    b = make_user(client, "B", "b@example.com")
    assert client.post("/checkins/", json=checkin(a)).status_code == 200
    assert client.post("/checkins/", json=checkin(a)).status_code == 409
    assert client.post("/checkins/", json=checkin(a, day="2026-12-02")).status_code == 200
    assert client.post("/checkins/", json=checkin(b)).status_code == 200


def test_invalid_checkin_values_are_rejected(client):
    uid = make_user(client)
    bad_bodies = [
        checkin(uid, sleep=40),
        checkin(uid, study=-1),
        checkin(uid, screen=25),
        checkin(uid, mood=0),
        checkin(uid, mood=6),
        checkin(uid, sleep="abc"),
        checkin(uid, day="not-a-date"),
    ]
    for body in bad_bodies:
        assert client.post("/checkins/", json=body).status_code == 422, body


def test_empty_and_incomplete_checkins_are_rejected(client):
    uid = make_user(client)
    assert client.post("/checkins/", json={}).status_code == 422
    incomplete = checkin(uid)
    del incomplete["mood_score"]
    assert client.post("/checkins/", json=incomplete).status_code == 422


# ---------- history ----------
def test_history_is_empty_for_new_user(client):
    uid = make_user(client)
    r = client.get(f"/history/{uid}")
    assert r.status_code == 200
    assert r.json() == []


def test_history_is_newest_first_and_respects_limit(client):
    uid = make_user(client)
    for day in ["2026-12-01", "2026-12-03", "2026-12-02"]:
        client.post("/checkins/", json=checkin(uid, day=day))
    dates = [row["date"] for row in client.get(f"/history/{uid}").json()]
    assert dates == ["2026-12-03", "2026-12-02", "2026-12-01"]
    assert len(client.get(f"/history/{uid}", params={"limit": 2}).json()) == 2
    assert client.get(f"/history/{uid}", params={"limit": 0}).status_code == 422


def test_history_only_shows_that_users_rows(client):
    a = make_user(client, "A", "a@example.com")
    b = make_user(client, "B", "b@example.com")
    client.post("/checkins/", json=checkin(a))
    assert client.get(f"/history/{b}").json() == []


# ---------- insights ----------
def test_insights_without_data_returns_404(client):
    uid = make_user(client)
    assert client.get(f"/insights/{uid}").status_code == 404


def test_insights_averages_are_correct(client):
    uid = make_user(client)
    client.post("/checkins/", json=checkin(uid, day="2026-12-01", sleep=6, study=2, screen=4, mood=2))
    client.post("/checkins/", json=checkin(uid, day="2026-12-02", sleep=8, study=4, screen=6, mood=4))
    d = client.get(f"/insights/{uid}").json()
    assert d["days_used"] == 2
    assert d["average_sleep_hours"] == 7.0
    assert d["average_study_hours"] == 3.0
    assert d["average_screen_time_hours"] == 5.0
    assert d["average_mood"] == 3.0


def test_insights_use_only_the_latest_seven_days(client):
    uid = make_user(client)
    for day in range(1, 10):
        client.post("/checkins/", json=checkin(uid, day=f"2026-12-{day:02d}"))
    assert client.get(f"/insights/{uid}").json()["days_used"] == 7


# ---------- prediction ----------
def test_predict_returns_a_complete_answer(client):
    r = client.post("/predict", json=good_predict_body())
    assert r.status_code == 200
    body = r.json()
    assert body["stress_level"] in LEVELS
    assert set(body["probabilities"]) == LEVELS
    assert 0.97 <= sum(body["probabilities"].values()) <= 1.03
    assert len(body["recommendations"]) >= 1
    assert "Not medical advice" in body["note"]


def test_predict_pet_mood_matches_stress_level(client):
    expected = {"Low": "happy", "Medium": "okay", "High": "worried"}
    for sleep, study, screen in [(8.5, 2, 2), (6.5, 5, 7), (3.5, 11, 13)]:
        body = client.post("/predict", json=good_predict_body(
            sleep_hours=sleep, study_hours=study, screen_time_hours=screen)).json()
        assert body["pet_mood"] == expected[body["stress_level"]]


def test_predict_works_without_mood(client):
    body = good_predict_body()
    del body["mood_score"]
    assert client.post("/predict", json=body).status_code == 200


def test_predict_rejects_bad_input(client):
    assert client.post("/predict", json=good_predict_body(sleep_hours=40)).status_code == 422
    assert client.post("/predict", json=good_predict_body(study_hours=-2)).status_code == 422
    assert client.post("/predict", json=good_predict_body(mood_score=9)).status_code == 422
    assert client.post("/predict", json={}).status_code == 422


# ---------- latest summary ----------
def test_latest_summary(client):
    uid = make_user(client)
    assert client.get(f"/users/{uid}/latest-summary").status_code == 404
    client.post("/checkins/", json=checkin(uid, sleep=4.5, study=9, screen=10))
    body = client.get(f"/users/{uid}/latest-summary").json()
    assert body["stress_label"] == "high"
