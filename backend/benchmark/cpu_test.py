# File: backend/benchmark/cpu_test.py
import time
import psutil
import multiprocessing # --- NEW --- To test all CPU cores

# --- NEW ---
# A simple, CPU-bound task for the processes to run
def _cpu_work_load(iterations_per_core):
    """A simple function that performs CPU-intensive calculations."""
    for _ in range(iterations_per_core):
        _ = 12345 * 54321

def run_cpu_test():
    """
    Performs both single-core and multi-core CPU benchmarks.
    """
    print("[CPU TEST] Running CPU benchmark (single & multi-core)...")
    
    # --- 1. Single-Core Test (Same as before) ---
    # We use a lower iteration count for the single-core test
    single_core_iterations = 1_000_000
    start_single = time.time()
    _cpu_work_load(single_core_iterations)
    end_single = time.time()
    
    duration_single = end_single - start_single
    cpu_usage = psutil.cpu_percent(interval=1) # Get usage after the load
    
    single_core_result = {
        "iterations": single_core_iterations,
        "cpu_usage": cpu_usage,
        "duration": round(duration_single, 4),
    }

    # --- 2. Multi-Core Test (NEW) ---
    start_multi = time.time()
    
    try:
        core_count = multiprocessing.cpu_count()
        # Use a larger total iteration count, divided among cores
        total_multi_iterations = 4_000_000 
        iterations_per_core = total_multi_iterations // core_count
        
        processes = []
        for _ in range(core_count):
            # Create a new process for each core
            p = multiprocessing.Process(target=_cpu_work_load, args=(iterations_per_core,))
            processes.append(p)
            p.start()
            
        # Wait for all processes to finish
        for p in processes:
            p.join() 
            
        end_multi = time.time()
        duration_multi = end_multi - start_multi
        
        multi_core_result = {
            "cores_tested": core_count,
            "total_iterations": total_multi_iterations,
            "duration": round(duration_multi, 4),
        }
        print(f"[CPU TEST] Multi-core test on {core_count} cores complete.")

    except Exception as e:
        print(f"[CPU TEST] Multi-core test failed: {e}")
        multi_core_result = {"error": str(e)}


    # --- 3. Combine Results ---
    result = {
        "test": "cpu",
        "single_core": single_core_result,
        "multi_core": multi_core_result
    }
    
    print("[CPU TEST] Complete:", result)
    return result

# Standalone test
if __name__ == "__main__":
    multiprocessing.freeze_support() # For Windows compatibility
    run_cpu_test()

