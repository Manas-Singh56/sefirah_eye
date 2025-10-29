#!/usr/bin/env python3
# File: backend/benchmark/concurrency_test.py

"""
Sefirah_Eye: Concurrency Benchmark

Tests the performance difference between multithreading and
multiprocessing for a CPU-bound task, demonstrating the
effect of the Python Global Interpreter Lock (GIL).
"""

import time
import psutil
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# --- Configuration ---
# Number of "work units" to process.
# Keep this low; multiprocessing has overhead.
NUM_TASKS = 5_000_000
# Number of workers to spawn, maxing out at available cores
# We use logical cores, as it's a good proxy for schedulable units.
WORKER_COUNT = min(8, psutil.cpu_count(logical=True) or 4)

def _cpu_work_load(iterations):
    """A simple CPU-bound task."""
    result = 0
    for i in range(iterations):
        result += i * i

def run_concurrency_test():
    """
    Runs the same CPU-bound workload using both threads and processes
    and returns the time taken for each.
    """
    print(f"[CONCURRENCY TEST] Starting. Testing with {WORKER_COUNT} workers...")
    
    # Calculate iterations for each worker
    iter_per_worker = NUM_TASKS // WORKER_COUNT
    if iter_per_worker == 0:
        iter_per_worker = 1

    results = {
        "test": "concurrency",
        "cores_tested": WORKER_COUNT,
        "tasks_per_worker": iter_per_worker
    }

    # --- 1. Test with ThreadPoolExecutor (Blocked by GIL) ---
    print("[CONCURRENCY TEST] Running with THREADS (expecting to be slow)...")
    start_thread = time.perf_counter()
    try:
        with ThreadPoolExecutor(max_workers=WORKER_COUNT) as executor:
            # Create a list of futures
            futures = [executor.submit(_cpu_work_load, iter_per_worker) for _ in range(WORKER_COUNT)]
            # Wait for all futures to complete
            for f in futures:
                f.result() # Wait for task to finish
    except Exception as e:
        print(f"[CONCURRENCY TEST] Thread test failed: {e}")
        results["thread_time"] = 0
        results["thread_error"] = str(e)
    else:
        results["thread_time"] = round(time.perf_counter() - start_thread, 4)
        print(f"[CONCURRENCY TEST] Thread test finished in {results['thread_time']}s")


    # --- 2. Test with ProcessPoolExecutor (Bypasses GIL) ---
    print("[CONCURRENCY TEST] Running with PROCESSES (expecting to be fast)...")
    start_process = time.perf_counter()
    try:
        with ProcessPoolExecutor(max_workers=WORKER_COUNT) as executor:
            futures = [executor.submit(_cpu_work_load, iter_per_worker) for _ in range(WORKER_COUNT)]
            for f in futures:
                f.result()
    except Exception as e:
        print(f"[CONCURRENCY TEST] Process test failed: {e}")
        results["process_time"] = 0
        results["process_error"] = str(e)
    else:
        results["process_time"] = round(time.perf_counter() - start_process, 4)
        print(f"[CONCURRENCY TEST] Process test finished in {results['process_time']}s")

    # --- 3. Calculate Ratio ---
    if results.get("thread_time", 0) > 0 and results.get("process_time", 0) > 0:
        results["process_speedup_x"] = round(results["thread_time"] / results["process_time"], 1)
    else:
        results["process_speedup_x"] = 0

    print(f"[CONCURRENCY TEST] Complete. Speedup: {results['process_speedup_x']}x")
    return results

# This __name__ == "__main__" block is CRITICAL for multiprocessing to work on Windows
if __name__ == "__main__":
    import json
    print(json.dumps(run_concurrency_test(), indent=2))
