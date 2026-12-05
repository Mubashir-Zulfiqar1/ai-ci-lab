import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]

# Warm up first, so cold-start effects do not pollute the timings.
for _ in range(10):
    parse_orders(SAMPLE)

# Time parse_orders(SAMPLE) 200 times, in milliseconds.
# (Timed without tracemalloc, because tracing adds noisy overhead.)
times = []
for _ in range(200):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    end = time.perf_counter()
    times.append((end - start) * 1000)

# Peak memory: same 200 calls, measured separately with tracemalloc.
tracemalloc.start()
for _ in range(200):
    parse_orders(SAMPLE)
_, peak_memory = tracemalloc.get_traced_memory()
tracemalloc.stop()

# Sort the times and pick the 95th and 99th percentiles.
times.sort()
p95 = times[int(0.95 * 200) - 1]
p99 = times[int(0.99 * 200) - 1]

with open(sys.argv[1], "w") as f:
    json.dump({"p95_ms": p95, "p99_ms": p99,
               "peak_memory_kb": peak_memory / 1024}, f)
print("p95_ms: %.3f  p99_ms: %.3f  peak_memory_kb: %.1f"
      % (p95, p99, peak_memory / 1024))
