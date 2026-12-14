"""
Module 1: Basic CPU Scheduling Algorithms (FCFS, SJF, SRTF)
Owner: Sadik Danbaro | Index Number: <YOUR_INDEX_NUMBER>
Course: Operating Systems - Valley View University
"""

import copy
from typing import List, Dict, Any
from src.models import Process, GanttEvent, SimulationResult


def _build_metrics(
    algorithm_name: str,
    original_processes: List[Process],
    completion_times: Dict[str, int],
    first_run_times: Dict[str, int],
    gantt_events: List[GanttEvent],
) -> SimulationResult:
    """Computes per-process and aggregate scheduling metrics."""
    process_metrics: List[Dict[str, Any]] = []
    total_waiting = 0
    total_turnaround = 0
    total_response = 0
    total_burst = 0

    for p in original_processes:
        ct = completion_times[p.pid]
        tat = ct - p.arrival_time
        wt = tat - p.burst_time
        rt = first_run_times[p.pid] - p.arrival_time

        total_waiting += wt
        total_turnaround += tat
        total_response += rt
        total_burst += p.burst_time

        process_metrics.append({
            "pid": p.pid,
            "arrival_time": p.arrival_time,
            "burst_time": p.burst_time,
            "priority": p.priority,
            "completion_time": ct,
            "turnaround_time": tat,
            "waiting_time": wt,
            "response_time": rt,
        })

    n = len(original_processes)
    total_elapsed = gantt_events[-1].end - gantt_events[0].start if gantt_events else 0
    cpu_util = (total_burst / total_elapsed * 100.0) if total_elapsed > 0 else 0.0
    throughput = (n / total_elapsed) if total_elapsed > 0 else 0.0

    summary_metrics = {
        "avg_waiting_time": round(total_waiting / n, 2) if n else 0.0,
        "avg_turnaround_time": round(total_turnaround / n, 2) if n else 0.0,
        "avg_response_time": round(total_response / n, 2) if n else 0.0,
        "cpu_utilization": round(cpu_util, 2),
        "throughput": round(throughput, 4),
    }

    return SimulationResult(
        algorithm_name=algorithm_name,
        gantt_events=gantt_events,
        process_metrics=process_metrics,
        summary_metrics=summary_metrics,
    )


def run_fcfs(processes: List[Process]) -> SimulationResult:
    """First-Come, First-Served (Non-Preemptive) with explicit CPU idle handling."""
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda p: p.arrival_time)

    current_time = 0
    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    for p in procs:
        if current_time < p.arrival_time:
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=p.arrival_time))
            current_time = p.arrival_time

        first_run_times[p.pid] = current_time
        end_time = current_time + p.burst_time
        gantt_events.append(GanttEvent(pid=p.pid, start=current_time, end=end_time))

        completion_times[p.pid] = end_time
        current_time = end_time

    return _build_metrics("FCFS", processes, completion_times, first_run_times, gantt_events)