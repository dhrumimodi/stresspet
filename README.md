# StressPet

Meet **Muse**, a virtual pet that reacts to your day. Log your sleep, study hours, screen time and mood, get a stress-level estimate, and receive small, practical suggestions.

> **StressPet is a wellness companion, not a medical tool.** It does not diagnose anything. If you feel low for many days, please talk to someone you trust or a professional.

## Screenshots

| Low stress | Medium stress | High stress |
|---|---|---|
| ![Low stress](docs/screenshots/today-low.png) | ![Medium stress](docs/screenshots/today-medium.png) | ![High stress](docs/screenshots/today-high.png) |

The three moods above were captured with the app's demo preview switch.

![History tab](docs/screenshots/history.png)


## Problem statement

Students often notice stress only when it is already high. Sleep, study load and screen time are easy to track, but hard to connect to how we feel. StressPet turns three daily habits into a simple stress-level estimate, shows trends over time, and gives small suggestions through a friendly virtual pet.

## Objectives

- Collect a daily check-in: sleep, study hours, screen time and mood.
- Predict a stress level (Low, Medium or High) from habits, using a model trained on a public student survey.
- Show history and trends so users can spot patterns.
- Give personalised, rule-based suggestions.
- Make the pet's look and messages change with the predicted level.
- Be honest about what the model can and cannot do.

## Features

- Daily check-in form with live stress estimate
- Muse, an animated pet with three expressions (Low, Medium, High) and simple interactions
- Colour-coded stress level and probability bars
- Personalised tips based on the user's own numbers
- History tab: last check-ins, trend charts and weekly averages
- REST API with input validation and error handling
- Automated tests (pytest)

## How it works

```mermaid
flowchart LR
    U([User]) --> S["Streamlit app<br/>app.py"]
    S -- "HTTP / JSON" --> A["FastAPI backend<br/>main.py"]
    A --> M["ML model<br/>stress_model.joblib"]
    A --> R["Rules<br/>scoring.py, recommendations.py"]
    A --> D[("PostgreSQL<br/>users, checkins")]
```

1. The user moves the sliders. Streamlit sends the values to `POST /predict`.
2. The backend runs the saved model and the recommendation rules, and returns the stress level, probabilities and tips.
3. Muse's expression, colours and message come from the returned stress level.
4. Saving a check-in stores the habits, mood, predicted level and timestamp in PostgreSQL.

## Tech stack

| Area | Tools |
|---|---|
| Language | Python |
| Backend | FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL, SQLAlchemy, psycopg2 |
| Data and ML | pandas, NumPy, scikit-learn, Joblib, Matplotlib, Seaborn |
| Frontend | Streamlit (custom CSS and an animated SVG pet) |
| Testing | pytest, httpx |

## Dataset

**University Student Stress Dataset**, Paul, Paul, Miah, Hamid and Hasan. Mendeley Data, Version 1, 2025. DOI: [10.17632/rc5htd5dfr.1](https://data.mendeley.com/datasets/rc5htd5dfr/1). License: CC BY 4.0.

It contains 3000 survey responses from undergraduate students in Bangladesh, with 18 columns. StressPet uses `Sleep_Hours`, `Study_Hours` and `Screen_Time` as inputs and `Stress_Level` (Low, Medium, High) as the target. See [data/DATA_SOURCE.md](data/DATA_SOURCE.md). The raw download is not included in this repository; the cleaned file used for training is `data/clean_students.csv`.

## Data preprocessing

Done in `notebooks/01_eda_cleaning.ipynb`:

1. Checked column types, missing values and duplicate rows, and removed duplicates.
2. Filled any missing numbers with the median and missing categories with the most common value.
3. Checked outliers with the IQR rule and removed only impossible values (below 0 or above 24 hours a day).
4. Explored the stress distribution, histograms, habits versus stress, and a correlation heatmap.

## Machine learning

Done in `notebooks/02_model_training.ipynb`:

- **Target:** `Stress_Level`. **Inputs:** sleep, study hours, screen time (the three things the app can collect from a user).
- **Split:** 80% training, 20% testing, with the same class mix in both.
- **Models compared:** Logistic Regression and Random Forest, each inside a scikit-learn pipeline that handles scaling and encoding.
- **Selection rule:** the simpler model wins unless the Random Forest is better by more than 2 accuracy points.
- **Saved with Joblib** to `models/stress_model.joblib`, so the API loads it once at startup.

## Model evaluation

Numbers below were produced by `evaluate_model.py` on the held-out test set.

<!-- METRICS:START -->
Selected model: **LogisticRegression**. Inputs: Sleep_Hours, Study_Hours, Screen_Time. Target: Stress_Level.

| Measure | Value |
|---|---|
| Training rows / test rows | 2400 / 600 |
| Test accuracy | 0.60 |
| Training accuracy | 0.60 |
| Train-test gap (overfitting check) | -0.00 |
| Baseline (always guess the biggest class) | 0.48 |

| Class | Precision | Recall | F1-score | Test rows |
|---|---|---|---|---|
| Low | 0.67 | 0.61 | 0.63 | 249 |
| Medium | 0.57 | 0.73 | 0.64 | 286 |
| High | 0.20 | 0.02 | 0.03 | 65 |
| Macro average | 0.48 | 0.45 | 0.43 | 600 |

Confusion matrix (rows = true class, columns = predicted class):

| True \ Predicted | Low | Medium | High |
|---|---|---|---|
| Low | 151 | 98 | 0 |
| Medium | 73 | 209 | 4 |
| High | 3 | 61 | 1 |
<!-- METRICS:END -->

## Recommendation engine

`recommendations.py` holds simple rules, not a model. Tips depend on the user's own sleep, screen time, study hours and mood, and Muse's message depends on the predicted stress level. For very low mood, it gently suggests talking to someone you trust or a professional.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Check the API is running |
| POST | `/users/` | Register a user |
| POST | `/checkins/` | Save a daily check-in (also stores the prediction) |
| GET | `/checkins/` | List all check-ins |
| GET | `/history/{user_id}` | A user's check-ins, newest first |
| GET | `/insights/{user_id}` | Averages over the last 7 check-ins |
| GET | `/users/{user_id}/latest-summary` | Rule-based habit score for the latest check-in |
| POST | `/predict` | Stress level, probabilities, pet mood and tips |

Interactive documentation is available at `http://127.0.0.1:8000/docs` while the server runs.

## Installation

You need Python 3.12 or newer (developed on 3.14) and a PostgreSQL database.

```powershell
git clone https://github.com/dhrumimodi/stresspet.git
cd Stresspet
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

On macOS or Linux, activate with `source venv/bin/activate` and copy with `cp .env.example .env`.

Open `.env` and set `DATABASE_URL` to your PostgreSQL connection string, then create the tables:

```powershell
python create_tables.py
```

## Running the app

Use two terminals, both with the virtual environment active:

```powershell
uvicorn main:app --reload
```

```powershell
streamlit run app.py
```

Open `http://localhost:8501`. Register a user with `POST /users/` in the API docs, and use that id in the sidebar (the first user created has id 1). To see the dashboard with sample data, run `python seed_demo.py` while the API is running; it creates a Demo User with 14 days of fake check-ins.

## Running the tests

```powershell
python -m pytest -q
```

The tests use an in-memory database, so they never touch your real data.

## Project structure

```text
Stresspet/
|-- app.py                  Streamlit dashboard and the Muse pet
|-- main.py                 FastAPI routes
|-- models.py               Database tables
|-- schemas.py              Request validation
|-- database.py             Database connection
|-- create_tables.py        Creates the tables
|-- scoring.py              Rule-based habit score
|-- recommendations.py      Tips and pet messages
|-- evaluate_model.py       Writes the metrics into this README
|-- seed_demo.py            Optional demo data
|-- models/                 Saved ML model
|-- data/                   Cleaned dataset and source notes
|-- notebooks/              EDA and model training notebooks
|-- tests/                  pytest tests
|-- docs/screenshots/       Screenshots used above
|-- .streamlit/config.toml  Theme colours
```

## Limitations

- **The label is partly a formula.** `Stress_Level` comes from a computed stress score that already uses workload, psychological ratings and lifestyle habits, so part of the model's accuracy reflects that formula and not natural stress. Treat the metrics as an upper bound.
- **Self-reported survey data** from undergraduates in one country, so the model may not fit other groups.
- **Only three habits are used.** The dataset has no mood column, so mood is used for tips and history, but not as a model input.
- **One model for everyone.** It is not personalised to a single user's patterns.
- **No login.** Users are selected by id, which is fine for a demo but not for real use.
- **Simple thresholds.** The tips use fixed rules, not clinical guidelines.
- **Not medical advice.** StressPet shows habit patterns only.

## Future scope

- User accounts and login
- Models personalised to a user's own history
- More habits, such as exercise and caffeine
- Per-prediction explanations (which habit mattered most)
- Reminders and a mobile-friendly deployment
- A conversational companion grounded in a curated wellness knowledge base, once safety checks are in place

## Acknowledgements

Dataset: Paul, S. K., Paul, R. R., Miah, A. S. M., Hamid, M. E., Hasan, M. A. F. M. R. (2025). University Student Stress Dataset. Mendeley Data, V1, doi: 10.17632/rc5htd5dfr.1 (CC BY 4.0).



