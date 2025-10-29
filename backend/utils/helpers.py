#!/usr/bin/env python3

"""
Sefirah_Eye: System Info Helper
(backend/utils/helpers.py)

Functions to gather system hardware and OS details.
"""

import platform
import psutil
import os
from typing import Dict, Any

# Ensure you have psutil installed: pip install psutil
try:
    import psutil
except ImportError:
    print("Error: 'psutil' library not found. Please install it: pip install psutil")
    psutil = None

def get_system_info() -> Dict[str, Any]:
    """
    Gathers key system and hardware information.
    """
    info = {"platform": {}, "cpu": {}, "memory": {}}

    # --- Platform Info ---
    info["platform"]["os"] = platform.system()
    info["platform"]["os_release"] = platform.release()
    info["platform"]["os_version"] = platform.version()
    info["platform"]["machine"] = platform.machine()
    info["platform"]["processor"] = platform.processor()
    info["platform"]["hostname"] = platform.node()

    if psutil:
        # --- CPU Info ---
        info["cpu"]["logical_cores"] = psutil.cpu_count(logical=True)
        info["cpu"]["physical_cores"] = psutil.cpu_count(logical=False)
        
        try:
            cpu_freq = psutil.cpu_freq()
            info["cpu"]["max_frequency_mhz"] = cpu_freq.max
            info["cpu"]["current_frequency_mhz"] = cpu_freq.current
        except Exception:
            info["cpu"]["frequency_mhz"] = "N/A (Access Denied or Not Supported)"

        # --- Memory Info ---
        mem = psutil.virtual_memory()
        info["memory"]["total_gb"] = round(mem.total / (1024**3), 2)
        info["memory"]["available_gb"] = round(mem.available / (1024**3), 2)
        info["memory"]["percent_used"] = mem.percent

    else:
        # Fallback if psutil is not available
        info["cpu"]["logical_cores"] = os.cpu_count()
        info["memory"]["total_gb"] = "N/A (psutil not installed)"

    return info

if __name__ == "__main__":
    """Prints system information when run directly."""
    import json
    print("--- Sefirah_Eye System Information ---")
    print(json.dumps(get_system_info(), indent=2))
    print("--------------------------------------")