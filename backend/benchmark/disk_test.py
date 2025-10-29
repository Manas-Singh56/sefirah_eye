import os
import time
import random # --- NEW --- For random read test

# --- NEW ---
def _run_disk_random_read_test(filename, num_reads=500, block_size=4096):
    """
    Performs a random read test on the created file to measure IOPS.
    """
    print("[DISK TEST] Starting random read (IOPS) test...")
    try:
        file_size = os.path.getsize(filename)
        if file_size < (block_size * num_reads):
             print("[DISK TEST] Warning: File too small for full random test.")
             num_reads = file_size // block_size
             if num_reads == 0:
                 return {"iops": 0, "error": "File too small for random read."}

        start_random = time.time()
        
        with open(filename, 'rb') as f:
            for _ in range(num_reads):
                # Seek to a random position in the file
                random_pos = random.randint(0, file_size - block_size)
                f.seek(random_pos)
                # Read one block
                f.read(block_size)
                
        duration_random = time.time() - start_random
        
        iops = 0
        if duration_random > 0:
            iops = num_reads / duration_random
            
        return {"iops": round(iops, 2), "reads": num_reads, "duration": round(duration_random, 4)}

    except Exception as e:
        print(f"[DISK TEST] Random read test failed: {e}")
        return {"iops": 0, "error": str(e)}


def run_disk_test():
    """
    Performs both sequential I/O and random read I/O tests.
    """
    print("[DISK TEST] Starting sequential write/read test...")
    filename = "temp_benchmark_file.txt"
    data = "SEFIRAH" * 1000  # A chunk of data
    
    # --- 1. Sequential Write Test ---
    start_write = time.time()
    try:
        with open(filename, "w", encoding="utf-8") as f:
            for _ in range(1000): # Low-stress iterations
                f.write(data)
            f.flush()
            os.fsync(f.fileno())
    except IOError as e:
        print(f"[DISK TEST] Write error: {e}")
        return {"test": "disk", "sequential": {"error": f"Write failed: {e}"}}
    write_duration = time.time() - start_write

    # --- 2. Sequential Read Test ---
    start_read = time.time()
    try:
        with open(filename, "r", encoding="utf-8") as f:
            _ = f.read()
    except IOError as e:
        print(f"[DISK TEST] Read error: {e}")
        if os.path.exists(filename): os.remove(filename)
        return {"test": "disk", "sequential": {"error": f"Read failed: {e}"}}
    read_duration = time.time() - start_read
    
    sequential_result = {
        "write_time": round(write_duration, 4),
        "read_time": round(read_duration, 4),
    }
    
    # --- 3. Random Read Test (NEW) ---
    # We run this on the file we just created
    random_result = _run_disk_random_read_test(filename)

    # --- 4. Cleanup ---
    try:
        os.remove(filename)
    except OSError as e:
        print(f"[DISK TEST] Warning: Could not remove temp file: {e}")

    # --- 5. Combine Results ---
    result = {
        "test": "disk",
        "sequential": sequential_result,
        "random": random_result
    }
    
    print("[DISK TEST] Complete:", result)
    return result

