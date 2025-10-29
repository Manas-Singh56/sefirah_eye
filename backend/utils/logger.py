import json
import os
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'logs') # ../../logs

def log_results(results: dict):
    """
    Saves a dictionary of results to a timestamped JSON file
    in the LOG_DIR directory.
    """
    
    # --- Ensure log directory exists ---
    try:
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)
            print(f"[Logger] Created log directory at {LOG_DIR}")
    except OSError as e:
        print(f"[Logger Error] Could not create log directory at '{LOG_DIR}': {e}")
        return

    # --- Generate Filename ---
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = os.path.join(LOG_DIR, f"result_{timestamp}.json")

    # --- Write File ---
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4)
        print(f"[Logger] Results saved in {filename}")
    except IOError as e:
        print(f"[Logger Error] Failed to write log file '{filename}': {e}")
    except TypeError as e:
        print(f"[Logger Error] Failed to serialize results to JSON: {e}")

