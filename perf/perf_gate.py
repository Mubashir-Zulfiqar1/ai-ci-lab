import json
import os
import sys

# Thresholds are configurable through environment variables
# (fractions, e.g. 0.10 means 10% worse than the baseline).
P95_THRESHOLD = float(os.environ.get("PERF_P95_THRESHOLD", "0.10"))
P99_THRESHOLD = float(os.environ.get("PERF_P99_THRESHOLD", "0.20"))
MEMORY_THRESHOLD = float(os.environ.get("PERF_MEMORY_THRESHOLD", "0.15"))

# Baseline and current JSON files: from the command line when given
# (as the CI workflow calls it), otherwise the default paths.
baseline_path = sys.argv[1] if len(sys.argv) > 1 else "perf/baseline.json"
current_path = sys.argv[2] if len(sys.argv) > 2 else "perf/current.json"

with open(baseline_path) as f:
    baseline = json.load(f)
with open(current_path) as f:
    current = json.load(f)

failed = []
checks = [
    ("p95_ms", P95_THRESHOLD),
    ("p99_ms", P99_THRESHOLD),
    ("peak_memory_kb", MEMORY_THRESHOLD),
]
for key, threshold in checks:
    base = baseline[key]
    now = current[key]
    worse = (now - base) / base
    if worse > threshold:
        failed.append("%s: baseline %.3f, current %.3f "
                      "(%.1f%% worse, limit %.0f%%)"
                      % (key, base, now, 100 * worse,
                         100 * threshold))
    else:
        print("%s OK: baseline %.3f, current %.3f (%.1f%%)"
              % (key, base, now, 100 * worse))

if failed:
    print("Performance regression:")
    for line in failed:
        print("  " + line)
    sys.exit(1)
print("Performance OK")
