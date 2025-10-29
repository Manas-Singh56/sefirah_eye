#!/usr/bin/env python3

"""
Sefirah_Eye: High-Precision Timer Utility
(backend/utils/timer.py)

Provides a simple context manager and class for timing operations.
"""

import time
from typing import Optional

class Timer:
    """
    A simple high-precision timer class.
    
    Example:
        timer = Timer()
        ... code to time ...
        duration = timer.stop()
        
    Or as a context manager:
        with Timer() as t:
            ... code to time ...
        print(f"Duration: {t.duration_sec}s")
    """
    def __init__(self):
        self._start_time: float = time.perf_counter()
        self._end_time: Optional[float] = None
        
    def start(self):
        """Restarts the timer."""
        self._start_time = time.perf_counter()
        self._end_time = None

    def stop(self) -> float:
        """
        Stops the timer and returns the elapsed duration in seconds.
        """
        if self._end_time is None:
            self._end_time = time.perf_counter()
        return self.duration_sec

    @property
    def duration_sec(self) -> float:
        """Returns the elapsed duration in seconds."""
        if self._end_time is None:
            # Timer is still running
            return time.perf_counter() - self._start_time
        else:
            return self._end_time - self._start_time
            
    def __enter__(self):
        """Start timer for context manager."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Stop timer for context manager."""
        self.stop()

if __name__ == "__main__":
    print("Running Timer tests...")
    
    # Test 1: Manual start/stop
    t1 = Timer()
    time.sleep(0.1)
    duration1 = t1.stop()
    print(f"Test 1 (Manual): Duration ~ {duration1:.4f}s (should be ~0.1s)")

    # Test 2: Context manager
    with Timer() as t2:
        time.sleep(0.2)
    print(f"Test 2 (Context): Duration ~ {t2.duration_sec:.4f}s (should be ~0.2s)")
    
    print("Timer tests complete.")