import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]

# Number of timed runs. 5000 (not 200): the 99th percentile of 200 runs is
# the 3rd-slowest value, so one slow call on a busy runner swings it by
# 20%+ and the gate fails on noise. With 5000 runs the p99 is the
# 51st-slowest value and is far more stable, while p95 stays comparable.
N_RUNS = 5000

# Warm up first, so cold-start effects do not pollute the timings.
for _ in range(10):
    parse_orders(SAMPLE)

# Time parse_orders(SAMPLE) N_RUNS times, in milliseconds.
# (Timed without tracemalloc, because tracing adds noisy overhead.)
times = []
for _ in range(N_RUNS):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    end = time.perf_counter()
    times.append((end - start) * 1000)

# Peak memory: same N_RUNS calls, measured separately with tracemalloc.
tracemalloc.start()
for _ in range(N_RUNS):
    parse_orders(SAMPLE)
_, peak_memory = tracemalloc.get_traced_memory()
tracemalloc.stop()

# Sort the times and pick the 95th and 99th percentiles.
times.sort()
p95 = times[int(0.95 * N_RUNS) - 1]
p99 = times[int(0.99 * N_RUNS) - 1]

with open(sys.argv[1], "w") as f:
    json.dump({"p95_ms": p95, "p99_ms": p99,
               "peak_memory_kb": peak_memory / 1024}, f)
print("p95_ms: %.3f  p99_ms: %.3f  peak_memory_kb: %.1f"
      % (p95, p99, peak_memory / 1024))
