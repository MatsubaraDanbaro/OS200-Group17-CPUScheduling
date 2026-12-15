"""
Module 2: Round Robin & Priority Scheduling with Aging
Owner: Heartwell Atsu | Index Number: 225EI01000157
Course: Operating Systems - Valley View University
"""

import copy
from collections import deque
from typing import List, Dict
from src.models import Process, GanttEvent, SimulationResult
from src.module1_basic import _build_metrics


def run_round_robin(processes: List[Process], time_quantum: int = 3) -> SimulationResult:
    """Round Robin scheduling with configurable time quantum and CPU idle handling."""
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda p: p.arrival_time)

    n = len(procs)
    completed = 0
    current_time = 0
    idx = 0
    ready_queue = deque()

    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        # Enqueue all processes that have arrived up to current_time
        while idx < n and procs[idx].arrival_time <= current_time:
            ready_queue.append(procs[idx])
            idx += 1

        if not ready_queue:
            next_arrival = procs[idx].arrival_time
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=next_arrival))
            current_time = next_arrival
            continue

        chosen = ready_queue.popleft()
        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = current_time

        run_time = min(time_quantum, chosen.remaining_time)
        end_time = current_time + run_time
        gantt_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=end_time))

        chosen.remaining_time -= run_time
        current_time = end_time

        # Enqueue newly arrived processes before re-adding preempted process
        while idx < n and procs[idx].arrival_time <= current_time:
            ready_queue.append(procs[idx])
            idx += 1

        if chosen.remaining_time > 0:
            ready_queue.append(chosen)
        else:
            completion_times[chosen.pid] = current_time
            completed += 1

    return _build_metrics(
        f"Round Robin (q={time_quantum})",
        processes,
        completion_times,
        first_run_times,
        gantt_events,
    )

def run_priority_aging(processes: List[Process], aging_interval: int = 5) -> SimulationResult:
    """
    Non-Preemptive Priority Scheduling with Aging.
    Lower priority number = higher priority (1 is highest).
    Every `aging_interval` time units spent waiting increases effective priority by 1.
    """
    procs = copy.deepcopy(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    is_completed = {p.pid: False for p in procs}

    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        ready_queue = [
            p for p in procs
            if p.arrival_time <= current_time and not is_completed[p.pid]
        ]

        if not ready_queue:
            next_arrival = min(
                p.arrival_time for p in procs if not is_completed[p.pid]
            )
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=next_arrival))
            current_time = next_arrival
            continue

        # Calculate effective priority after aging boost (minimum priority value capped at 1)
        def effective_priority(proc: Process) -> int:
            wait_duration = current_time - proc.arrival_time
            boost = (wait_duration // aging_interval) if aging_interval > 0 else 0
            return max(1, proc.priority - boost)

        chosen = min(ready_queue, key=lambda p: (effective_priority(p), p.arrival_time))

        first_run_times[chosen.pid] = current_time
        end_time = current_time + chosen.burst_time
        gantt_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=end_time))

        completion_times[chosen.pid] = end_time
        is_completed[chosen.pid] = True
        completed += 1
        current_time = end_time

    return _build_metrics(
        f"Priority + Aging (interval={aging_interval})",
        processes,
        completion_times,
        first_run_times,
        gantt_events,
    )