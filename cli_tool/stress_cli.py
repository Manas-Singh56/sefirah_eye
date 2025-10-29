#!/usr/bin/env python3

"""
Sefirah_Eye: Command-Line Interface (CLI)
(cli_tool/stress_cli.py)

Runs the benchmark suite from the terminal and prints a summary report.
"""

import sys
import os
import argparse
import time
import json

# --- Path Fixing ---
# This allows the CLI to import modules from the 'backend' directory
# by adding the project's root directory ('sefirah_eye/') to the path.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, PROJECT_ROOT)

try:
    from backend.benchmark import cpu_test, memory_test, disk_test, scorer
    from backend.utils import helpers
    from backend.utils.logger import log, LOG_FILE
except ImportError as e:
    print(f"Fatal Error: Could not import backend modules. {e}", file=sys.stderr)
    print(f"Please ensure 'backend' directory exists at: {os.path.join(PROJECT_ROOT, 'backend')}", file=sys.stderr)
    sys.exit(1)

# --- Helper Functions for Printing ---

def print_header(text: str):
    """Prints a formatted header."""
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)

def print_result(test_name: str, result: dict):
    """Prints a one-line summary of a test result."""
    if not result:
        print(f" [!] {test_name:<10} ... FAILED (Test did not return results)")
        return
        
    score = result.get('score', 0.0)
    duration = result.get('duration_sec', 0.0)
    print(f" [✓] {test_name:<10} ... Score: {score:<6} (in {duration:.2f}s)")

def print_final_score(final_report: dict):
    """Prints the final OS Performance Index."""
    score = final_report.get('os_performance_index', 0.0)
    print("-" * 60)
    print(f" 🏆 Final OS Performance Index: {score}")
    print("-" * 60)

# --- Main Execution ---

def main():
    """
    Main function to parse arguments and run benchmarks.
    """
    parser = argparse.ArgumentParser(description="Sefirah_Eye OS Benchmark CLI")
    parser.add_argument(
        '--run_all', 
        action='store_true', 
        default=True, 
        help="Run all benchmarks (cpu, memory, disk). (Default)"
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help="Print detailed JSON output for each test to the console."
    )
    parser.add_argument(
        '--json_out',
        type=str,
        metavar="FILE_PATH",
        help="Save the full JSON report to the specified file."
    )
    
    args = parser.parse_args()

    if not args.run_all:
        print("No operation specified. Use --run_all to start.")
        parser.print_help()
        sys.exit(0)

    print_header("Sefirah_Eye Benchmark Engine v1.0")
    log.info("CLI Benchmark run started...")
    start_time = time.perf_counter()

    # --- 1. System Info ---
    print("Gathering system information...")
    try:
        sys_info = helpers.get_system_info()
        print(f"  > OS:       {sys_info['platform']['os']} {sys_info['platform']['os_release']}")
        print(f"  > Host:     {sys_info['platform']['hostname']}")
        print(f"  > CPU:      {sys_info['cpu']['logical_cores']} cores @ {sys_info['cpu'].get('max_frequency_mhz', 'N/A')} MHz")
        print(f"  > Memory:   {sys_info['memory']['total_gb']} GB Total")
    except Exception as e:
        log.error(f"Could not get full system info: {e}")
        print("  > Could not get full system info. Check logs.")

    print_header("Running Benchmarks...")

    # --- 2. Run Tests ---
    cpu_results = cpu_test.run_cpu_test(verbose=args.verbose)
    print_result("CPU", cpu_results)
    
    mem_results = memory_test.run_memory_test(verbose=args.verbose)
    print_result("Memory", mem_results)
    
    disk_results = disk_test.run_disk_test(verbose=args.verbose)
    print_result("Disk", disk_results)

    # --- 3. Calculate Score ---
    final_report = scorer.calculate_final_score(cpu_results, mem_results, disk_results)
    print_final_score(final_report)
    
    total_duration = time.perf_counter() - start_time

    # --- 4. Final Report ---
    full_report = {
        "cli_run_at": time.asctime(),
        "total_duration_sec": round(total_duration, 2),
        "system_info": sys_info,
        "final_score": final_report,
        "benchmark_results": {
            "cpu": cpu_results,
            "memory": mem_results,
            "disk": disk_results
        }
    }
    
    if args.json_out:
        try:
            with open(args.json_out, 'w', encoding='utf-8') as f:
                json.dump(full_report, f, indent=2)
            print(f"\nFull JSON report saved to: {args.json_out}")
        except IOError as e:
            log.error(f"Failed to write JSON report to {args.json_out}: {e}")
            print(f"\n[!] Error: Could not save JSON report to {args.json_out}")
            
    print(f"\nBenchmark suite finished in {total_duration:.2f} seconds.")
    print(f"Detailed logs are available in: {os.path.abspath(LOG_FILE)}")


if __name__ == "__main__":
    main()