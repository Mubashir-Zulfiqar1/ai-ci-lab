import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, f1_score, precision_score,
                             recall_score)
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]
df = pd.read_csv("ml/build_history.csv")

X = df[FEATURES]
y = df["failed"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

models = {"logreg": LogisticRegression(max_iter=5000),
          "forest": RandomForestClassifier(random_state=42)}
scores = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred)
    recall = recall_score(y_test, pred)
    false_alarm = fp / (fp + tn)
    f1 = f1_score(y_test, pred)
    scores[name] = f1
    print("%s: precision=%.4f recall=%.4f false_alarm_rate=%.4f f1=%.4f"
          % (name, precision, recall, false_alarm, f1))

best = max(scores, key=scores.get)
joblib.dump(models[best], "ml/model.joblib")
print("saved ml/model.joblib (%s, best F1)" % best)
