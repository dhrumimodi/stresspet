"""Score the saved model on the held-out test split and write the numbers into README.md."""
import re

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

FEATURES = ["Sleep_Hours", "Study_Hours", "Screen_Time"]
TARGET = "Stress_Level"
LABELS = ["Low", "Medium", "High"]

df = pd.read_csv("data/clean_students.csv")
X, y = df[FEATURES], df[TARGET]

# Same split as the training notebook, so the model is judged only on days it never saw.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = joblib.load("models/stress_model.joblib")
model_name = type(model.named_steps["model"]).__name__

pred_test = model.predict(X_test)
train_acc = accuracy_score(y_train, model.predict(X_train))
test_acc = accuracy_score(y_test, pred_test)
baseline = y_test.value_counts(normalize=True).max()
report = classification_report(y_test, pred_test, labels=LABELS, output_dict=True, zero_division=0)
cm = confusion_matrix(y_test, pred_test, labels=LABELS)

lines = [
    f"Selected model: **{model_name}**. Inputs: {', '.join(FEATURES)}. Target: {TARGET}.",
    "",
    "| Measure | Value |",
    "|---|---|",
    f"| Training rows / test rows | {len(X_train)} / {len(X_test)} |",
    f"| Test accuracy | {test_acc:.2f} |",
    f"| Training accuracy | {train_acc:.2f} |",
    f"| Train-test gap (overfitting check) | {train_acc - test_acc:.2f} |",
    f"| Baseline (always guess the biggest class) | {baseline:.2f} |",
    "",
    "| Class | Precision | Recall | F1-score | Test rows |",
    "|---|---|---|---|---|",
]
for label in LABELS:
    r = report[label]
    lines.append(f"| {label} | {r['precision']:.2f} | {r['recall']:.2f} | {r['f1-score']:.2f} | {int(r['support'])} |")
m = report["macro avg"]
lines.append(f"| Macro average | {m['precision']:.2f} | {m['recall']:.2f} | {m['f1-score']:.2f} | {len(X_test)} |")
lines += [
    "",
    "Confusion matrix (rows = true class, columns = predicted class):",
    "",
    "| True \\ Predicted | Low | Medium | High |",
    "|---|---|---|---|",
]
for label, row in zip(LABELS, cm):
    lines.append(f"| {label} | {row[0]} | {row[1]} | {row[2]} |")

block = "\n".join(lines)
print(block)

with open("README.md", encoding="utf-8") as f:
    text = f.read()
pattern = r"<!-- METRICS:START -->.*?<!-- METRICS:END -->"
if not re.search(pattern, text, flags=re.S):
    raise SystemExit("README.md has no METRICS markers. Create README.md first.")
new_text = re.sub(pattern, lambda _: "<!-- METRICS:START -->\n" + block + "\n<!-- METRICS:END -->", text, flags=re.S)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(new_text)
print("\nREADME.md updated with the real metrics.")
