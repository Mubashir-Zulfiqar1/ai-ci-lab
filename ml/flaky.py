import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# Add a 1/0 column for failed runs.
df["fail"] = (df["result"] == "fail").astype(int)


def flip_rate(group):
    """Flips / (runs - 1); a flip is a run whose result differs
    from the previous run."""
    flips = (group.diff() != 0).sum()
    return flips / (len(group) - 1)


rates = df.groupby("test")["fail"].apply(flip_rate)
rates = rates.sort_values(ascending=False)
print("Flaky tests ranked by flip rate:")
for test, rate in rates.items():
    print("  %s: %.2f" % (test, rate))

quarantine = rates[rates >= 0.20].index.tolist()
with open("quarantine.txt", "w") as f:
    for test in quarantine:
        f.write(test + "\n")
print("quarantined:", quarantine)
