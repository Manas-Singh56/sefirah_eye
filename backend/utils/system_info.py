#!/usr/bin/env python3
# File: backend/utils/system_info.py

"""
Sefirah_Eye: System Info Utility

Gathers static hardware and OS information.
"""

import platform
import psutil

def get_system_specs():
    """
    Returns a dictionary of key system specifications.
    """
    try:
        mem = psutil.virtual_memory()
        specs = {
            "os": f"{platform.system()} {platform.release()}",
            "cpu": platform.processor() or "N/A",
            "cores": f"{psutil.cpu_count(logical=True)} Logical ( {psutil.cpu_count(logical=False)} Physical )",
            "ram_gb": round(mem.total / (1024**3), 2)
        }
    except Exception as e:
        print(f"[SYSTEM_INFO] Error gathering specs: {e}")
        specs = {"error": str(e)}
        
    return specs

if __name__ == "__main__":
    import json
    print(json.dumps(get_system_specs(), indent=2))
