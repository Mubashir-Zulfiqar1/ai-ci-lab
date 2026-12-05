import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]


def diff_features(base):
    """Run git diff against base and return the 5 features as a dict."""
    out = subprocess.run(
        ["git", "diff", "--numstat", base + "...HEAD"],
        capture_output=True, text=True, check=True).stdout
    files_changed = 0
    lines_changed = 0
    deps_updated = 0
    seen = set()
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        added, deleted, path = parts
        seen.add(path)
        if added != "-":
            lines_changed += int(added) + int(deleted)
        if path == "requirements.txt" and added != "-":
            deps_updated += int(added)
    files_changed = len(seen)

    # author_recent_commits: commits by the HEAD author in the last
    # 7 days, counted from the git log.
    author = subprocess.run(
        ["git", "log", "-1", "--format=%an"],
        capture_output=True, text=True, check=True).stdout.strip()
    log = subprocess.run(
        ["git", "log", "--author=" + author, "--since=7 days ago",
         "--oneline"],
        capture_output=True, text=True, check=True).stdout
    author_recent_commits = len([ln for ln in log.splitlines()
                                 if ln.strip()])

    # test_duration_trend: no duration history exists in the repo, so
    # use the latest recorded trend from ml/build_history.csv.
    history = pd.read_csv("ml/build_history.csv")
    test_duration_trend = float(history["test_duration_trend"].iloc[-1])

    return {"files_changed": files_changed,
            "lines_changed": lines_changed,
            "deps_updated": deps_updated,
            "test_duration_trend": test_duration_trend,
            "author_recent_commits": author_recent_commits}


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

model = joblib.load("ml/model.joblib")
row = pd.DataFrame([feats])[FEATURES]
prob = float(model.predict_proba(row)[0][1])
if prob < 0.30:
    level = "LOW"
elif prob < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"
print("Build risk: %s (%.4f)" % (level, prob))

# Top 2 reasons: coefficient * feature value, largest first.
# (For a random forest, use feature importances instead.)
if hasattr(model, "coef_"):
    reasons = sorted(
        zip(FEATURES, model.coef_[0] * row.iloc[0].values),
        key=lambda pair: pair[1], reverse=True)[:2]
else:
    reasons = sorted(
        zip(FEATURES, model.feature_importances_),
        key=lambda pair: pair[1], reverse=True)[:2]
for name, value in reasons:
    print("  %s: %.2f" % (name, value))

with open("risk_comment.md", "w") as f:
    f.write("## Build risk: %s (%.4f)\n\n" % (level, prob))
    f.write("Top reasons:\n")
    for name, value in reasons:
        f.write("- %s: %.2f\n" % (name, value))
with open("risk_level.txt", "w") as f:
    f.write(level)

github_output = os.environ.get("GITHUB_OUTPUT")
if github_output:
    with open(github_output, "a") as f:
        f.write("level=%s\n" % level)
