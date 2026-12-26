from recommendations import get_recommendations
from scoring import stress_label, stress_score


def test_stress_score_extremes():
    bad_day = {"sleep_hours": 4.5, "study_hours": 9, "screen_time_hours": 10}
    good_day = {"sleep_hours": 8, "study_hours": 1, "screen_time_hours": 2}
    assert stress_score(bad_day) > stress_score(good_day)
    assert stress_label(stress_score(bad_day)) == "high"
    assert stress_label(stress_score(good_day)) == "low"


def test_tips_depend_on_the_inputs():
    tips = " ".join(get_recommendations(4.5, 8, 10, 1, "High")["tips"])
    assert "going to bed" in tips
    assert "Screen time is very high" in tips
    assert "long study day" in tips
    assert "counsellor" in tips


def test_healthy_day_gets_positive_tips_only():
    tips = " ".join(get_recommendations(8, 3, 4, 4, "Low")["tips"])
    assert "sleep looks healthy" in tips
    assert "Good mood today" in tips
    assert "Screen time" not in tips


def test_mood_tips_are_skipped_when_mood_is_missing():
    tips = " ".join(get_recommendations(8, 3, 4, None, "Low")["tips"])
    assert "mood" not in tips.lower()


def test_pet_mood_follows_the_level():
    assert get_recommendations(7, 3, 4, 3, "Low")["pet_mood"] == "happy"
    assert get_recommendations(7, 3, 4, 3, "Medium")["pet_mood"] == "okay"
    assert get_recommendations(7, 3, 4, 3, "High")["pet_mood"] == "worried"
    assert get_recommendations(7, 3, 4, 3, "Unknown")["pet_mood"] == "okay"
