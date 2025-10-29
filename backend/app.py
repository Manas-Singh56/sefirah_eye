# # #!/usr/bin/env python3

# # """
# # Sefirah_Eye: Backend API Server
# # (backend/app.py)

# # Provides a Flask API to run benchmarks and retrieve results.
# # """

# # import time
# # from flask import Flask, jsonify, request

# # # --- Local Imports ---
# # # This assumes you run `flask run` or `python app.py` from the `backend/` directory
# # # or that the project root is in your PYTHONPATH.
# # try:
# #     from benchmark import cpu_test, memory_test, disk_test, scorer
# #     from utils import helpers
# #     from utils.logger import log
# # except ImportError as e:
# #     print(f"ImportError: {e}. Make sure you are running from the 'backend' directory")
# #     print("or the 'sefirah_eye' project root is in your PYTHONPATH.")
# #     exit(1)

# # # Ensure you have Flask installed: pip install Flask
# # app = Flask(__name__)

# # @app.route('/')
# # def index():
# #     """Welcome endpoint."""
# #     return jsonify({
# #         "project": "Sefirah_Eye",
# #         "status": "API is running",
# #         "endpoints": {
# #             "/run_all": "GET - Runs all benchmarks and returns a final score.",
# #             "/get_system_info": "GET - Returns hardware/OS information."
# #         }
# #     })

# # @app.route('/get_system_info', methods=['GET'])
# # def get_info():
# #     """Returns detailed system information."""
# #     log.info("API request: /get_system_info")
# #     system_info = helpers.get_system_info()
# #     return jsonify(system_info)

# # @app.route('/run_all', methods=['GET'])
# # def run_all_tests():
# #     """
# #     Runs the full benchmark suite (CPU, Memory, Disk) and returns
# #     a consolidated JSON report with the final score.
# #     """
# #     log.info("API request: /run_all")
# #     start_time = time.perf_counter()
    
# #     # Get verbosity from query param (e.g., /run_all?verbose=true)
# #     verbose = request.args.get('verbose', 'false').lower() == 'true'
    
# #     log.info(f"Verbose mode: {verbose}")

# #     # --- Run Benchmarks ---
# #     system_info = helpers.get_system_info()
# #     cpu_results = cpu_test.run_cpu_test(verbose=verbose)
# #     mem_results = memory_test.run_memory_test(verbose=verbose)
# #     disk_results = disk_test.run_disk_test(verbose=verbose)

# #     # --- Calculate Final Score ---
# #     final_score_report = scorer.calculate_final_score(
# #         cpu_results, 
# #         mem_results, 
# #         disk_results
# #     )
    
# #     end_time = time.perf_counter()
# #     total_duration = round(end_time - start_time, 2)
# #     log.info(f"Full benchmark suite finished in {total_duration}s")

# #     # --- Compile Final Report ---
# #     full_report = {
# #         "report_generated_at": time.asctime(),
# #         "total_benchmark_duration_sec": total_duration,
# #         "system_info": system_info,
# #         "final_score": final_score_report,
# #         "benchmark_results": {
# #             "cpu": cpu_results or {"error": "Test failed or did not run"},
# #             "memory": mem_results or {"error": "Test failed or did not run"},
# #             "disk": disk_results or {"error": "Test failed or did not run"}
# #         }
# #     }
    
# #     return jsonify(full_report)

# # if __name__ == '__main__':
# #     """
# #     Run the Flask app in debug mode.
# #     Execute with: python backend/app.py
# #     """
# #     print("Starting Sefirah_Eye Flask server at http://127.0.0.1:5000")
# #     print("Press CTRL+C to stop.")
# #     app.run(host='0.0.0.0', port=5000, debug=True)
# # File: backend/app.py
# # File: backend/app.py
# # File: backend/app.py
# import sys
# import os
# from flask import Flask, jsonify, render_template
# from flask_cors import CORS # Import CORS

# # --- Path Fixing ---
# # Add the project root (sefirah_eye) to the Python path
# SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
# sys.path.insert(0, PROJECT_ROOT)

# # We are running from the 'backend' folder, so we can import 'benchmark'
# try:
#     from backend.benchmark.cpu_test import run_cpu_test
#     from backend.benchmark.memory_test import run_memory_test
#     from backend.benchmark.disk_test import run_disk_test
#     from backend.benchmark.scorer import score_results
#     from backend.utils.logger import log_results
# except ImportError as e:
#     print(f"FATAL: Could not import benchmark modules. {e}")
#     print(f"Current sys.path: {sys.path}")
#     print("Please ensure __init__.py files exist and you are running 'python backend/app.py' from the project root.")
#     sys.exit(1)

# app = Flask(__name__)
# # Enable CORS for all routes
# CORS(app) 

# @app.route('/')
# def index():
#     """
#     Serves the main dashboard page.
#     """
#     # Renders the HTML file from the 'templates' folder
#     return render_template('index.html')

# @app.route("/run", methods=["GET"])
# def run_all_benchmarks():
#     """
#     Runs all benchmarks and returns the JSON results.
#     """
#     print("[API] /run endpoint triggered. Starting all benchmarks...")
    
#     # 1. Run Tests
#     results = {
#         "cpu": run_cpu_test(),
#         "memory": run_memory_test(),
#         "disk": run_disk_test(),
#     }
    
#     # 2. Score Results
#     score = score_results(results)
    
#     # 3. Log Results
#     # We combine them for a complete log file
#     full_report = {"results": results, "score": score}
#     log_results(full_report)
    
#     print("[API] Benchmarks complete. Returning JSON.")
#     return jsonify(full_report)

# if __name__ == "__main__":
#     print(f"Starting Sefirah_Eye Flask server on http://127.0.0.1:5000")
#     print(f"Project Root (for imports): {PROJECT_ROOT}")
#     app.run(debug=True, port=5000)

#!/usr/bin/env python3
# File: backend/app.py

"""
Sefirah_Eye: Backend API Server (Upgraded)

Provides a Flask API to run benchmarks, retrieve results,
get system info, and browse run history.
"""

import sys
import os
import json
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

# --- Project Path Setup ---
# This ensures we can import from 'benchmark' and 'utils'
# Assumes you run `python backend/app.py` from the project root `sefirah_eye/`
PROJECT_ROOT = os.path.dirname(os.path.abspath(sys.path[0]))
sys.path.insert(0, PROJECT_ROOT)
print(f"Project Root (for imports): {PROJECT_ROOT}")

# --- NEW --- Define LOG_DIR for history
LOG_DIR = os.path.join(PROJECT_ROOT, 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# --- Local Imports ---
try:
    # --- UPDATED --- Added new imports
    from backend.benchmark.cpu_test import run_cpu_test
    from backend.benchmark.memory_test import run_memory_test
    from backend.benchmark.disk_test import run_disk_test
    from backend.benchmark.concurrency_test import run_concurrency_test
    from backend.benchmark.scorer import score_results
    from backend.utils.logger import log_results
    from backend.utils.system_info import get_system_specs
except ImportError as e:
    print(f"FATAL: Could not import benchmark modules. {e}")
    print(f"Current sys.path: {sys.path}")
    print("Please ensure __init__.py files exist and you are running from the project root.")
    sys.exit(1)

# --- App Setup ---
app = Flask(__name__, template_folder='templates')
CORS(app) # Allow our frontend to call our backend

print(f"Starting Sefirah_Eye Flask server on http://127.0.0.1:5000")

# --- Routes ---

@app.route('/')
def index():
    """
    Serves the main HTML dashboard.
    """
    return render_template('index.html')

@app.route('/run', methods=['GET', 'POST'])
def run_all_benchmarks():
    """
    Triggers the full benchmark suite.
    """
    print("[API] /run endpoint triggered. Starting all benchmarks...")
    
    # Run all tests sequentially
    results = {
        "cpu": run_cpu_test(),
        "memory": run_memory_test(),
        "disk": run_disk_test(),
        "concurrency": run_concurrency_test() # --- NEW --- Run concurrency test
    }
    
    # Score the raw results
    score_report = score_results(results)
    
    # Combine into a final report
    final_report = {
        "results": results,
        "score": score_report
    }
    
    # Log the full report
    log_results(final_report)
    
    print("[API] /run complete. Returning JSON report.")
    return jsonify(final_report)

# --- NEW --- Tier 3: System Info Endpoint
@app.route('/get_system_info', methods=['GET'])
def get_info():
    """
    Returns the static system hardware/OS info.
    """
    print("[API] /get_system_info endpoint triggered.")
    return jsonify(get_system_specs())

# --- NEW --- Tier 2: History List Endpoint
@app.route('/get_history', methods=['GET'])
def get_history():
    """
    Scans the logs directory and returns a list of past runs.
    """
    print("[API] /get_history endpoint triggered.")
    history = []
    try:
        # Sort files by name (which is chronological)
        log_files = sorted(os.listdir(LOG_DIR), reverse=True)
        
        for filename in log_files:
            if filename.startswith("result_") and filename.endswith(".json"):
                try:
                    # Extract date/time from filename: "result_YYYYMMDD_HHMMSS.json"
                    timestamp_str = filename.replace("result_", "").replace(".json", "")
                    date_str = timestamp_str.split("_")[0]
                    time_str = timestamp_str.split("_")[1]
                    pretty_date = f"{date_str[0:4]}-{date_str[4:6]}-{date_str[6:8]} {time_str[0:2]}:{time_str[2:4]}"
                    
                    # Open file to get just the total score (to keep this fast)
                    with open(os.path.join(LOG_DIR, filename), 'r') as f:
                        log_data = json.load(f)
                        score = log_data.get('score', {}).get('total_score', 0.0)
                    
                    history.append({
                        "id": filename,
                        "date": pretty_date,
                        "score": score
                    })
                except Exception as e:
                    print(f"Warning: Could not parse log file {filename}. Error: {e}")
                    
    except Exception as e:
        print(f"Error: Could not read log directory {LOG_DIR}. Error: {e}")
        return jsonify({"error": str(e)}), 500

    # Return the 15 most recent runs
    return jsonify(history[:15])

# --- NEW --- Tier 2: History Detail Endpoint
@app.route('/get_log_detail', methods=['GET'])
def get_log_detail():
    """
    Returns the full JSON content of a specific log file.
    """
    log_id = request.args.get('id')
    if not log_id:
        return jsonify({"error": "No log 'id' provided."}), 400

    # --- Security Check ---
    # os.path.basename ensures no "directory traversal" (e.g., ../../...)
    secure_filename = os.path.basename(log_id)
    file_path = os.path.join(LOG_DIR, secure_filename)

    print(f"[API] /get_log_detail loading: {file_path}")

    if not os.path.exists(file_path):
        return jsonify({"error": "Log file not found."}), 404
        
    try:
        with open(file_path, 'r') as f:
            log_data = json.load(f)
        return jsonify(log_data)
    except Exception as e:
        print(f"Error: Could not read log file {file_path}. Error: {e}")
        return jsonify({"error": str(e)}), 500

# This is critical for letting `run_concurrency_test` spawn new processes
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

