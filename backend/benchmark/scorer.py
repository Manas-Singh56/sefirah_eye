
# # --- Reference values for scoring (no change) ---
# REF_CPU_SINGLE_DURATION = 0.5
# REF_CPU_MULTI_DURATION = 0.8
# REF_MEM_PERCENT = 50.0
# REF_DISK_SEQ_TIME = 2.0
# REF_DISK_RANDOM_IOPS = 2000.0

# # --- NEW ---
# # This function analyzes the scores and raw data to provide simple insights.
# def _generate_insights(results, scores):
#     """
#     Generates human-readable insights based on the benchmark results.
#     """
#     insights = {}

#     # --- CPU Insights ---
#     cpu_score = scores.get('cpu', 0)
#     if cpu_score > 85:
#         insights['cpu'] = "Excellent CPU performance. Both single and multi-core tests are fast."
#     elif cpu_score > 60:
#         insights['cpu'] = "Good overall CPU performance."
#     else:
#         insights['cpu'] = "CPU performance is a potential bottleneck for demanding tasks."

#     # --- Memory Insights ---
#     mem_score = scores.get('memory', 0)
#     try:
#         mem_percent = results.get('memory', {}).get('percent', 0)
#         if mem_score < 50 and mem_percent > 75:
#             insights['memory'] = f"High system memory usage ({mem_percent}%) is impacting the score. Closing applications may improve performance."
#         elif mem_score < 70:
#             insights['memory'] = "Memory allocation is slightly slow or system usage is high."
#         else:
#             insights['memory'] = "Memory performance is solid."
#     except Exception:
#         insights['memory'] = "Memory test data was inconclusive."


#     # --- Disk Insights ---
#     disk_score = scores.get('disk', 0)
#     try:
#         # Check the raw performance numbers
#         seq_time = results.get('disk', {}).get('sequential', {}).get('write_time', 0) + results.get('disk', {}).get('sequential', {}).get('read_time', 0)
#         random_iops = results.get('disk', {}).get('random', {}).get('iops', 0)

#         if disk_score > 85:
#             insights['disk'] = "Excellent disk performance. Both sequential and random I/O are fast."
#         elif random_iops < (REF_DISK_RANDOM_IOPS / 4):
#             # This is a key insight: good sequential (high score) but bad random (low IOPS)
#             insights['disk'] = "This drive shows slow random I/O performance (low IOPS), which can make apps and the OS feel sluggish, even with good sequential speeds."
#         elif seq_time > (REF_DISK_SEQ_TIME * 1.5):
#             insights['disk'] = "Sequential read/write speeds are a bottleneck. This can affect large file copies."
#         else:
#             insights['disk'] = "Disk performance appears to be balanced and average."
            
#     except Exception:
#         insights['disk'] = "Disk test data was inconclusive."

#     return insights

# # --- UPDATED ---
# # The main score_results function is updated to call the new insights function
# def score_results(results):
#     """
#     Calculates a simple weighted score based on benchmark results.
#     """
#     print("[SCORER] Calculating final score...")
#     scores = {}
    
#     # --- 1. CPU Score ---
#     cpu_single_score = 0
#     cpu_multi_score = 0
#     if "cpu" in results and isinstance(results["cpu"], dict):
#         if "single_core" in results["cpu"] and "duration" in results["cpu"]["single_core"]:
#             duration = results["cpu"]["single_core"]["duration"]
#             cpu_single_score = (REF_CPU_SINGLE_DURATION / max(duration, 0.01)) * 100
#         if "multi_core" in results["cpu"] and "duration" in results["cpu"]["multi_core"]:
#             duration = results["cpu"]["multi_core"]["duration"]
#             cpu_multi_score = (REF_CPU_MULTI_DURATION / max(duration, 0.01)) * 100
#     cpu_score = (cpu_single_score * 0.3) + (cpu_multi_score * 0.7)
#     scores["cpu"] = round(max(0, min(100, cpu_score)), 2)

#     # --- 2. Memory Score ---
#     mem_score = 0
#     if "memory" in results and isinstance(results["memory"], dict) and "percent" in results["memory"]:
#         mem_score = max(0, 100 - results["memory"]["percent"])
#     scores["memory"] = round(max(0, min(100, mem_score)), 2)

#     # --- 3. Disk Score ---
#     disk_seq_score = 0
#     disk_random_score = 0
#     if "disk" in results and isinstance(results["disk"], dict):
#         if "sequential" in results["disk"]:
#             seq_data = results["disk"]["sequential"]
#             if "write_time" in seq_data and "read_time" in seq_data:
#                 total_io_time = seq_data["write_time"] + seq_data["read_time"]
#                 disk_seq_score = (REF_DISK_SEQ_TIME / max(total_io_time, 0.01)) * 100
#         if "random" in results["disk"] and "iops" in results["disk"]["random"]:
#             iops = results["disk"]["random"]["iops"]
#             disk_random_score = (iops / REF_DISK_RANDOM_IOPS) * 100
#     disk_score = (disk_seq_score * 0.5) + (disk_random_score * 0.5)
#     scores["disk"] = round(max(0, min(100, disk_score)), 2)

#     # --- 4. Final Score ---
#     valid_scores = [scores["cpu"], scores["memory"], scores["disk"]]
#     total = round(sum(valid_scores) / 3, 2)
    
#     # --- 5. Generate Insights (NEW) ---
#     print("[SCORER] Generating insights...")
#     insights = _generate_insights(results, scores)
    
#     final_result = {
#         "total_score": total,
#         "component_scores": scores,
#         "insights": insights  # --- NEW --- Attach insights to the final report
#     }
    
#     print("[SCORER] Complete:", final_result)
#     return final_result
# File: backend/benchmark/scorer.py

# --- Reference values for scoring (no change) ---
REF_CPU_SINGLE_DURATION = 0.5
REF_CPU_MULTI_DURATION = 0.8
REF_MEM_PERCENT = 50.0
REF_DISK_SEQ_TIME = 2.0
REF_DISK_RANDOM_IOPS = 2000.0
# --- NEW --- Reference for concurrency
# A 4x speedup (on a 4+ core machine) is a "good" score
REF_CONCURRENCY_SPEEDUP = 4.0 

# --- UPDATED --- Now generates insights for all tests
def _generate_insights(results, scores):
    """
    Generates human-readable insights based on the benchmark results.
    """
    insights = {}
    
    # --- CPU Insights ---
    cpu_score = scores.get('cpu', 0)
    if cpu_score > 85:
        insights['cpu'] = "Excellent CPU performance. Both single and multi-core tests are fast."
    elif cpu_score > 60:
        insights['cpu'] = "Good overall CPU performance."
    else:
        insights['cpu'] = "CPU performance is a potential bottleneck for demanding tasks."

    # --- Memory Insights ---
    mem_score = scores.get('memory', 0)
    try:
        mem_percent = results.get('memory', {}).get('percent', 0)
        if mem_score < 50 and mem_percent > 75:
            insights['memory'] = f"High system memory usage ({mem_percent}%) is impacting the score. Closing applications may improve performance."
        elif mem_score < 70:
            insights['memory'] = "Memory allocation is slightly slow or system usage is high."
        else:
            insights['memory'] = "Memory performance is solid."
    except Exception: pass

    # --- Disk Insights ---
    disk_score = scores.get('disk', 0)
    try:
        random_iops = results.get('disk', {}).get('random', {}).get('iops', 0)
        if disk_score > 85:
            insights['disk'] = "Excellent disk performance. Both sequential and random I/O are fast."
        elif disk_score > 60 and random_iops < (REF_DISK_RANDOM_IOPS / 4):
            insights['disk'] = "This drive shows slow random I/O (low IOPS), which can make apps feel sluggish, even with good sequential speeds."
        elif disk_score < 60:
            insights['disk'] = "Disk performance is a significant bottleneck. An SSD upgrade would provide a major boost."
        else:
            insights['disk'] = "Disk performance is balanced and average."
    except Exception: pass

    # --- NEW --- Concurrency Insights
    concurrency_score = scores.get('concurrency', 0)
    try:
        speedup = results.get('concurrency', {}).get('process_speedup_x', 0)
        if speedup > (REF_CONCURRENCY_SPEEDUP * 0.9):
             insights['concurrency'] = f"Excellent OS scheduling. CPU-bound tasks were {speedup}x faster using all cores."
        elif speedup > 1.5:
            insights['concurrency'] = f"Good OS scheduling. Multi-processing was {speedup}x faster than single-threaded."
        elif speedup <= 1.5:
             insights['concurrency'] = "Concurrency test was inconclusive or cores are not being utilized effectively by the OS."
        if results.get('concurrency', {}).get('thread_time', 0) == 0:
             insights['concurrency'] = "Concurrency test failed to run."
    except Exception: pass

    return insights

# --- UPDATED --- Main function now scores 4 components
def score_results(results):
    """
    Calculates a simple weighted score based on benchmark results.
    """
    print("[SCORER] Calculating final score...")
    scores = {}
    
    # --- 1. CPU Score (no change) ---
    cpu_single_score = 0
    cpu_multi_score = 0
    if "cpu" in results and isinstance(results["cpu"], dict):
        if "single_core" in results["cpu"] and "duration" in results["cpu"]["single_core"]:
            duration = results["cpu"]["single_core"]["duration"]
            cpu_single_score = (REF_CPU_SINGLE_DURATION / max(duration, 0.01)) * 100
        if "multi_core" in results["cpu"] and "duration" in results["cpu"]["multi_core"]:
            duration = results["cpu"]["multi_core"]["duration"]
            cpu_multi_score = (REF_CPU_MULTI_DURATION / max(duration, 0.01)) * 100
    cpu_score = (cpu_single_score * 0.3) + (cpu_multi_score * 0.7)
    scores["cpu"] = round(max(0, min(100, cpu_score)), 2)

    # --- 2. Memory Score (no change) ---
    mem_score = 0
    if "memory" in results and isinstance(results["memory"], dict) and "percent" in results["memory"]:
        mem_score = max(0, 100 - results["memory"]["percent"])
    scores["memory"] = round(max(0, min(100, mem_score)), 2)

    # --- 3. Disk Score (no change) ---
    disk_seq_score = 0
    disk_random_score = 0
    if "disk" in results and isinstance(results["disk"], dict):
        if "sequential" in results["disk"]:
            seq_data = results["disk"]["sequential"]
            if "write_time" in seq_data and "read_time" in seq_data:
                total_io_time = seq_data["write_time"] + seq_data["read_time"]
                disk_seq_score = (REF_DISK_SEQ_TIME / max(total_io_time, 0.01)) * 100
        if "random" in results["disk"] and "iops" in results["disk"]["random"]:
            iops = results["disk"]["random"]["iops"]
            disk_random_score = (iops / REF_DISK_RANDOM_IOPS) * 100
    disk_score = (disk_seq_score * 0.5) + (disk_random_score * 0.5)
    scores["disk"] = round(max(0, min(100, disk_score)), 2)

    # --- 4. NEW: Concurrency Score ---
    concurrency_score = 0
    if "concurrency" in results and isinstance(results["concurrency"], dict):
        speedup = results["concurrency"].get("process_speedup_x", 0)
        # Score is based on how close the speedup is to the reference (e.g., 4x)
        concurrency_score = (speedup / REF_CONCURRENCY_SPEEDUP) * 100
    scores["concurrency"] = round(max(0, min(100, concurrency_score)), 2)

    # --- 5. Final Score (UPDATED) ---
    # Now an average of 4 components
    valid_scores = [scores["cpu"], scores["memory"], scores["disk"], scores["concurrency"]]
    total = round(sum(valid_scores) / len(valid_scores), 2)
    
    # --- 6. Generate Insights (UPDATED) ---
    print("[SCORER] Generating insights...")
    insights = _generate_insights(results, scores)
    
    final_result = {
        "total_score": total,
        "component_scores": scores,
        "insights": insights
    }
    
    print("[SCORER] Complete:", final_result)
    return final_result

