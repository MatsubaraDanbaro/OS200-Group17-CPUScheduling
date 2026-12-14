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