def stress_score(row):
    score = 0

    # Sleep
    if row["sleep_hours"] < 6:
        score += 40
    elif row["sleep_hours"] < 7:
        score += 20

    # Screen time
    if row["screen_time_hours"] > 7:
        score += 30
    elif row["screen_time_hours"] > 5:
        score += 15

    # Study time
    if row["study_hours"] > 8:
        score += 20
    elif row["study_hours"] > 6:
        score += 10

    return score


def stress_label(score):
    if score < 25:
        return "low"
    elif score < 50:
        return "medium"
    else:
        return "high"

