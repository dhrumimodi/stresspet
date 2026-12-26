import joblib
import pandas as pd
import pytest

FEATURES = ["Sleep_Hours", "Study_Hours", "Screen_Time"]


@pytest.fixture(scope="module")
def model():
    return joblib.load("models/stress_model.joblib")


def frame(*rows):
    return pd.DataFrame([dict(zip(FEATURES, r)) for r in rows])


def test_model_has_the_three_stress_classes(model):
    assert set(model.classes_) == {"Low", "Medium", "High"}


def test_probabilities_sum_to_one_on_a_grid(model):
    rows = [(s, st, sc) for s in (3, 5, 7, 9) for st in (0, 4, 8, 12) for sc in (0, 4, 8, 14)]
    probs = model.predict_proba(frame(*rows))
    assert probs.shape == (len(rows), 3)
    assert all(abs(p.sum() - 1) < 1e-6 for p in probs)


def test_extreme_inputs_do_not_crash(model):
    out = model.predict(frame((0, 0, 0), (24, 24, 24), (0, 24, 24), (24, 0, 0)))
    assert set(out) <= {"Low", "Medium", "High"}


def test_poor_habits_have_at_least_as_much_high_stress_as_good_habits(model):
    """Sanity check on direction. If this fails, the model barely reacts to habits."""
    good = model.predict_proba(frame((8.5, 2, 2)))[0]
    bad = model.predict_proba(frame((3.5, 10, 12)))[0]
    high = list(model.classes_).index("High")
    assert bad[high] >= good[high]
