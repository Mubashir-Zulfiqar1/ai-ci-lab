import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})

# Two new features (definitions are in ml/metrics.md):
# test_duration_trend: seconds by which the test suite's average
# duration changed per build over the last 10 builds. Bigger changes
# slow the suite down, so it grows with lines_changed plus noise.
df["test_duration_trend"] = (0.5 + 0.001 * df["lines_changed"]
                             + rng.normal(0, 0.5, n))
# author_recent_commits: commits by the build's author in the 7 days
# before the build (0-20). Busier authors fail slightly more often.
df["author_recent_commits"] = rng.integers(0, 21, n)

# Build a failure score that grows with every feature.
score = (0.04 * df["files_changed"]
         + 0.0015 * df["lines_changed"]
         + 0.25 * df["deps_updated"]
         + 0.15 * df["test_duration_trend"]
         + 0.05 * df["author_recent_commits"]
         - 3.9
         + rng.normal(0, 0.5, n))
# Turn the score into a probability and sample failed (0 or 1).
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)
print("build_history.csv: %d rows, %d failures (%.1f%%)"
      % (len(df), int(df["failed"].sum()),
         100 * df["failed"].mean()))

# Write ml/test_runs.csv: 5 tests x 20 runs; two tests flip often.
tests = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.0,
    "test_checkout": 0.30,
    "test_payment": 0.45,
}
rows = []
for name, p_fail in tests.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < p_fail else "pass"
        rows.append({"test": name, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print("test_runs.csv: %d rows" % len(rows))
