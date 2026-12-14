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

def run_sjf(processes: List[Process]) -> SimulationResult:
    """Shortest Job First (Non-Preemptive) with CPU idle handling."""
    procs = copy.deepcopy(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    is_completed = {p.pid: False for p in procs}

    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        # Filter processes that have arrived and are not yet completed
        ready_queue = [
            p for p in procs
            if p.arrival_time <= current_time and not is_completed[p.pid]
        ]

        if not ready_queue:
            # Advance clock to the next arriving process
            next_arrival = min(
                p.arrival_time for p in procs if not is_completed[p.pid]
            )
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=next_arrival))
            current_time = next_arrival
            continue

        # Pick process with shortest burst time (tie-break by arrival time)
        chosen = min(ready_queue, key=lambda p: (p.burst_time, p.arrival_time))

        first_run_times[chosen.pid] = current_time
        end_time = current_time + chosen.burst_time
        gantt_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=end_time))

        completion_times[chosen.pid] = end_time
        is_completed[chosen.pid] = True
        completed += 1
        current_time = end_time

    return _build_metrics("SJF (Non-Preemptive)", processes, completion_times, first_run_times, gantt_events)

def run_srtf(processes: List[Process]) -> SimulationResult:
    """Shortest Remaining Time First (Preemptive SJF) with contiguous Gantt merging."""
    procs = copy.deepcopy(processes)
    n = len(procs)
    completed = 0
    current_time = 0

    raw_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        ready_queue = [
            p for p in procs
            if p.arrival_time <= current_time and p.remaining_time > 0
        ]

        if not ready_queue:
            raw_events.append(GanttEvent(pid="IDLE", start=current_time, end=current_time + 1))
            current_time += 1
            continue

        # Pick process with smallest remaining time (tie-break by arrival time)
        chosen = min(ready_queue, key=lambda p: (p.remaining_time, p.arrival_time))

        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = current_time

        raw_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=current_time + 1))
        chosen.remaining_time -= 1
        current_time += 1

        if chosen.remaining_time == 0:
            completion_times[chosen.pid] = current_time
            completed += 1

    # Merge consecutive 1-unit slices belonging to the same PID or IDLE
    gantt_events: List[GanttEvent] = []
    for event in raw_events:
        if gantt_events and gantt_events[-1].pid == event.pid:
            gantt_events[-1].end = event.end
        else:
            gantt_events.append(event)

    return _build_metrics("SRTF (Preemptive)", processes, completion_times, first_run_times, gantt_events)