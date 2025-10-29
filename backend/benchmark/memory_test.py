# #!/usr/bin/env python3

# """
# Sefirah_Eye: Memory Benchmark Module
# (backend/benchmark/memory_test.py)

# Tests memory performance by allocating, modifying, and de-allocating
# a large block of memory.
# """

# import time
# import psutil
# from typing import Dict, Any, Optional

# # --- Local Imports ---
# # Assumes script is run from the project root or 'backend' is in PYTHONPATH
# try:
#     from utils.logger import log
#     from utils.timer import Timer
# except ImportError:
#     # Fallback for standalone execution
#     import logging
#     log = logging.getLogger(__name__)
#     log.setLevel(logging.INFO)
#     log.addHandler(logging.StreamHandler())
#     from timeit import default_timer as perf_counter
#     class Timer: # Dummy timer for standalone
#         def __init__(self): self._start = perf_counter()
#         def stop(self): return perf_counter() - self._start

# # --- Configuration ---

# # Default size of memory block to test (in Megabytes)
# # This will be adjusted down if system doesn't have enough free RAM.
# DEFAULT_TEST_SIZE_MB = 1024  # 1 GB

# # Number of operations (e.g., writes) to perform on the memory block
# # to ensure it's "dirtied" and not just lazily allocated.
# OPERATIONS_PER_MB = 10

# # Reference speed (MB/s) for scoring.
# # A system achieving this speed (Allocation + Operation) gets ~100.
# # This value is arbitrary and needs calibration.
# REFERENCE_SPEED_MBPS = 8000.0 

# def run_memory_test(verbose: bool = False) -> Optional[Dict[str, Any]]:
#     """
#     Runs a memory allocation and operation benchmark.

#     Args:
#         verbose: If True, prints test results to the console.

#     Returns:
#         A dictionary containing benchmark results, or None if an error occurs.
#     """
#     log.info("Starting Memory benchmark...")
    
#     try:
#         # --- Check available memory ---
#         available_mem_mb = psutil.virtual_memory().available / (1024**2)
#         test_size_mb = DEFAULT_TEST_SIZE_MB

#         if available_mem_mb < (test_size_mb + 100): # +100MB buffer
#             test_size_mb = int(available_mem_mb * 0.5) # Use 50% of available
#             if test_size_mb < 100: # Min test size
#                 log.error(f"Not enough free memory to run test (need > 100MB). Aborting.")
#                 return None
#             log.warning(
#                 f"Low available memory ({available_mem_mb:.0f}MB). "
#                 f"Reducing test size to {test_size_mb}MB."
#             )

#         test_size_bytes = test_size_mb * 1024 * 1024
#         num_operations = test_size_mb * OPERATIONS_PER_MB
        
#         data_block = None
#         timer = Timer()

#         # --- Start Benchmark ---
#         try:
#             # 1. Allocation
#             log.info(f"Allocating {test_size_mb}MB memory block...")
#             data_block = bytearray(test_size_bytes)
            
#             # 2. Operation (Write/Modify)
#             # Perform operations to ensure memory is paged in and "dirty"
#             log.info(f"Performing {num_operations:,} write operations...")
#             step = test_size_bytes // num_operations if num_operations > 0 else 1
#             if step == 0: step = 1
            
#             for i in range(0, test_size_bytes, step):
#                 data_block[i] = 0xAA # Write a test value
                
#         except MemoryError:
#             duration_sec = timer.stop()
#             log.critical(
#                 f"MemoryError after {duration_sec:.2f}s. "
#                 f"Failed to allocate or operate on {test_size_mb}MB."
#             )
#             return {
#                 "test": "memory",
#                 "test_size_mb": test_size_mb,
#                 "duration_sec": round(duration_sec, 4),
#                 "speed_mbps": 0,
#                 "score": 0.0,
#                 "error": "MemoryError"
#             }
        
#         duration_sec = timer.stop()
#         # --- End Benchmark ---

#         # Total "work" is allocation (size) + operations.
#         # We simplify this to speed of allocation + modification.
#         speed_mbps = 0.0
#         if duration_sec > 0:
#             speed_mbps = test_size_mb / duration_sec
        
#         # --- Scoring ---
#         # Score is linearly proportional to speed, capped at 100.
#         score = (speed_mbps / REFERENCE_SPEED_MBPS) * 100.0
#         score = max(0.0, min(100.0, score)) # Clamp score

#         result = {
#             "test": "memory",
#             "test_size_mb": test_size_mb,
#             "operations": num_operations,
#             "duration_sec": round(duration_sec, 4),
#             "speed_mbps": round(speed_mbps, 2),
#             "score": round(score, 2)
#         }
        
#         # 3. De-allocation (cleanup)
#         log.info("Cleaning up memory block...")
#         del data_block

#         log_message = (
#             f"Memory Test Complete: "
#             f"Size={result['test_size_mb']}MB, "
#             f"Duration={result['duration_sec']}s, "
#             f"Speed={result['speed_mbps']}MB/s, "
#             f"Score={result['score']}"
#         )
#         log.info(log_message)

#         if verbose:
#             print(f"--- Memory Benchmark Result --- \n{result}\n-----------------------------")

#         return result

#     except Exception as e:
#         log.critical(f"An critical error occurred during Memory benchmark: {e}", exc_info=True)
#         return None

# if __name__ == "__main__":
#     """Allows the script to be run directly for testing purposes."""
#     print(f"Running Sefirah_Eye Memory Benchmark (standalone test)...")
#     print(f"Testing with ~{DEFAULT_TEST_SIZE_MB}MB block...")
    
#     results = run_memory_test(verbose=True)
    
#     if results:
#         print("\nStandalone test finished successfully.")
#     else:
#         print("\nStandalone test encountered an error.")
# File: backend/benchmark/memory_test.py
import psutil, time

# --- LOW STRESS: Reduced allocation from 200MB to 50MB ---
def run_memory_test(size_mb=50):
    """
    Allocates a significant block of memory to test allocation
    and check system impact.
    """
    print(f"[MEMORY TEST] Allocating {size_mb}MB memory...")
    start = time.time()
    data = []
    try:
        # Allocate memory in 1MB chunks
        for _ in range(size_mb):
            data.append(b"x" * 1024 * 1024)
            
        mem = psutil.virtual_memory()
        duration = time.time() - start
        result = {
            "test": "memory",
            "allocated_mb": size_mb,
            "used_memory_bytes": mem.used,
            "percent": mem.percent,
            "duration": round(duration, 4),
        }
    except MemoryError:
        result = {"test": "memory", "error": "Memory allocation failed"}
    finally:
        del data # Explicitly free the memory
        
    print("[MEMORY TEST] Complete:", result)
    return result

