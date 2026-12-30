"""Benchmark every copied submission locally, on the same inputs, many times.

For each problem that has a generator below, every file in
study/<section>/<problem>/submissions/ is timed on identical inputs at the
problem's largest allowed size. Each sample runs a batch of calls (so even
sub-microsecond solutions are measurable) and is reported per call. Memory is
the peak the solution allocates while running, measured with tracemalloc,
excluding the input it is given.

Every submission's answers are compared with the first submission's; a
mismatch is recorded, so a wrong submission is never ranked as fast.

Results go to study/bench/results.json, which build.py puts on the cards.

Usage: python3 study/bench/bench.py [problem-slug ...]
"""
import contextlib
import gc
import io
import json
import platform
import random
import statistics
import subprocess
import sys
import time
import tracemalloc
from pathlib import Path
from typing import List, Optional

STUDY = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "results.json"
SAMPLES, WARMUP, BUDGET_S = 100, 5, 20  # fewer samples only if 100 would take over BUDGET_S


# ---------- inputs: one generator per problem, at the largest allowed size
# Each returns (make_args, call, batch): make_args() builds fresh arguments for
# one batch (not timed), call(Solution, args) runs the batch and returns answers.

def g_binary_search(rng):
    nums = sorted(rng.sample(range(-10**4, 10**4), 10**4))
    targets = [rng.choice(nums) if i % 2 else rng.randint(-10**4, 10**4) for i in range(200)]
    return (lambda: (nums, targets),
            lambda S, a: [S().search(a[0], t) for t in a[1]], len(targets))


def g_search_2d_matrix(rng):
    m = n = 100
    vals = sorted(rng.sample(range(-10**4, 10**4), m * n))
    matrix = [vals[i * n:(i + 1) * n] for i in range(m)]
    targets = [rng.choice(vals) if i % 2 else rng.randint(-10**4, 10**4) for i in range(200)]
    return (lambda: (matrix, targets),
            lambda S, a: [S().searchMatrix(a[0], t) for t in a[1]], len(targets))


def g_eating_bananas(rng):
    cases = []
    for _ in range(5):
        piles = [rng.randint(1, 10**9) for _ in range(10**4)]
        cases.append((piles, rng.randint(len(piles), 3 * len(piles))))
    return (lambda: [(p[:], h) for p, h in cases],
            lambda S, a: [S().minEatingSpeed(p, h) for p, h in a], len(cases))


def _rotated(rng, n):
    base = sorted(rng.sample(range(-5000, 5000), n))
    k = rng.randrange(n)
    return base[k:] + base[:k]


def g_find_minimum(rng):
    arrays = [_rotated(rng, 1000) for _ in range(200)]
    return (lambda: [a[:] for a in arrays],
            lambda S, a: [S().findMin(x) for x in a], len(arrays))


def g_find_target(rng):
    cases = []
    for _ in range(200):
        a = _rotated(rng, 1000)
        cases.append((a, rng.choice(a) if rng.random() < .5 else rng.randint(-5000, 5000)))
    # copies per batch: two of the submissions sort their input in place
    return (lambda: [(a[:], t) for a, t in cases],
            lambda S, a: [S().search(x, t) for x, t in a], len(cases))


def g_time_map(rng):
    # Worst case: one key with a long history, so each get searches 10,000 entries.
    ops, t = [], 0
    for _ in range(10**4):
        t += rng.randint(1, 3)
        ops.append(("set", "key", f"v{t}", t))
    gets = [("get", "key", rng.randint(0, t + 5)) for _ in range(1000)]

    def run(TimeMap, a):
        tm, out = TimeMap(), []
        for op in a[0]:
            tm.set(op[1], op[2], op[3])
        for op in a[1]:
            out.append(tm.get(op[1], op[2]))
        return out
    return (lambda: (ops, gets), run, len(ops) + len(gets))


GENERATORS = {
    "binary-search": (g_binary_search, "Solution"),
    "search-2d-matrix": (g_search_2d_matrix, "Solution"),
    "eating-bananas": (g_eating_bananas, "Solution"),
    "find-minimum-in-rotated-sorted-array": (g_find_minimum, "Solution"),
    "find-target-in-rotated-sorted-array": (g_find_target, "Solution"),
    "time-based-key-value-store": (g_time_map, "TimeMap"),
}


def load(path: Path, cls: str):
    ns = {"List": List, "Optional": Optional}
    exec(compile(path.read_text(), str(path), "exec"), ns)
    return ns[cls]


def measure(S, make_args, call, batch):
    sink = io.StringIO()  # some submissions still print debug lines
    with contextlib.redirect_stdout(sink):
        args = make_args()
        t0 = time.perf_counter(); answers = call(S, args); first = time.perf_counter() - t0
        samples = max(15, min(SAMPLES, int(BUDGET_S / max(first, 1e-9))))
        for _ in range(min(WARMUP, samples)):
            call(S, make_args())
        times = []
        for _ in range(samples):
            args = make_args()
            gc.collect(); gc.disable()
            t0 = time.perf_counter_ns(); call(S, args); t1 = time.perf_counter_ns()
            gc.enable()
            times.append((t1 - t0) / batch / 1000)  # microseconds per call
        args = make_args()
        tracemalloc.start(); call(S, args)
        peak = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    return answers, times, peak, len(sink.getvalue()), samples


def machine():
    info = {"python": platform.python_version(), "os": platform.platform(terse=True)}
    try:
        info["cpu"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
        batt = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
        info["power"] = "battery" if "discharging" in batt else "mains"
    except OSError:
        pass
    return info


def main(only):
    results = json.loads(OUT.read_text()) if OUT.exists() else {"problems": {}}
    results["machine"] = machine()
    results["method"] = {"samples": SAMPLES, "warmup": WARMUP, "unit": "microseconds per call",
                         "memory": "peak bytes allocated by the solution (tracemalloc), input excluded"}
    for slug, (gen, cls) in GENERATORS.items():
        if only and slug not in only:
            continue
        dirs = list(STUDY.glob(f"[0-9]* */{slug}/submissions"))
        if not dirs:
            print(f"skip {slug}: no submissions copied")
            continue
        make_args, call, batch = gen(random.Random(20261230))
        subs = sorted(dirs[0].glob("submission-*.py"), key=lambda p: (int(p.stem.split("-")[1]), p.name))
        rows, reference = {}, None
        for f in subs:
            answers, times, peak, printed, samples = measure(load(f, cls), make_args, call, batch)
            if reference is None:
                reference = answers
            rows[f.name] = {
                "min": round(min(times), 3), "median": round(statistics.median(times), 3),
                "mean": round(statistics.mean(times), 3), "max": round(max(times), 3),
                "peak_kb": round(peak / 1024, 1), "correct": answers == reference,
                "prints": printed > 0, "samples": samples,
            }
            r = rows[f.name]
            print(f"{slug:42} {f.name:24} median {r['median']:>10.3f} us  min {r['min']:>10.3f}  "
                  f"peak {r['peak_kb']:>8.1f} KB  {'ok' if r['correct'] else 'MISMATCH'}{'  (prints)' if r['prints'] else ''}")
        results["problems"][slug] = {"batch": batch, "submissions": rows}
    results["generated"] = time.strftime("%Y-%m-%d %H:%M")
    OUT.write_text(json.dumps(results, indent=1) + "\n")
    print(f"-> {OUT.relative_to(STUDY.parent)}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
