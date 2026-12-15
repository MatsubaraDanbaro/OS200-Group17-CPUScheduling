"""
Module 3: Multi-Level Feedback Queue (MLFQ) & Context-Switch Cost
Owner: <SAMUEL ASOMANING> | Index Number: <226EI01000185>
Course: Operating Systems - Valley View University
"""

import copy
from collections import deque
from typing import List, Dict
from src.models import Process, GanttEvent, SimulationResult
from src.module1_basic import _build_metrics


def run_rr_with_context_switch(
    processes: List[Process],
    time_quantum: int = 3,
    context_switch_cost: int = 1,
) -> SimulationResult:
    """
    Round Robin scheduling that explicitly accounts for Context-Switch overhead (`CS`)
    whenever the CPU switches from one process to a different process.
    """
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda p: p.arrival_time)

    n = len(procs)
    completed = 0
    current_time = 0
    idx = 0
    ready_queue = deque()
    last_pid = None

    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        while idx < n and procs[idx].arrival_time <= current_time:
            ready_queue.append(procs[idx])
            idx += 1

        if not ready_queue:
            next_arrival = procs[idx].arrival_time
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=next_arrival))
            current_time = next_arrival
            last_pid = None
            continue

        chosen = ready_queue.popleft()

        # Apply context-switch overhead if switching between two different processes
        if last_pid is not None and last_pid != chosen.pid and context_switch_cost > 0:
            cs_end = current_time + context_switch_cost
            gantt_events.append(GanttEvent(pid="CS", start=current_time, end=cs_end))
            current_time = cs_end
            while idx < n and procs[idx].arrival_time <= current_time:
                ready_queue.append(procs[idx])
                idx += 1

        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = current_time

        run_time = min(time_quantum, chosen.remaining_time)
        end_time = current_time + run_time
        gantt_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=end_time))

        chosen.remaining_time -= run_time
        current_time = end_time
        last_pid = chosen.pid

        while idx < n and procs[idx].arrival_time <= current_time:
            ready_queue.append(procs[idx])
            idx += 1

        if chosen.remaining_time > 0:
            ready_queue.append(chosen)
        else:
            completion_times[chosen.pid] = current_time
            completed += 1

    return _build_metrics(
        f"RR + Context Switch (q={time_quantum}, cs={context_switch_cost})",
        processes,
        completion_times,
        first_run_times,
        gantt_events,
    )


def run_mlfq(
    processes: List[Process],
    q0_quantum: int = 2,
    q1_quantum: int = 4,
    context_switch_cost: int = 0,
) -> SimulationResult:
    """
    3-Level Multi-Level Feedback Queue (MLFQ):
      - Queue 0 (Highest): Round Robin with quantum = q0_quantum
      - Queue 1 (Medium):  Round Robin with quantum = q1_quantum
      - Queue 2 (Lowest):  FCFS
    Processes using their full time slice are demoted to the next lower queue.
    """
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda p: p.arrival_time)

    n = len(procs)
    completed = 0
    current_time = 0
    idx = 0
    last_pid = None

    q0, q1, q2 = deque(), deque(), deque()
    gantt_events: List[GanttEvent] = []
    completion_times: Dict[str, int] = {}
    first_run_times: Dict[str, int] = {}

    while completed < n:
        while idx < n and procs[idx].arrival_time <= current_time:
            q0.append(procs[idx])
            idx += 1

        if q0:
            level, chosen, quantum = 0, q0.popleft(), q0_quantum
        elif q1:
            level, chosen, quantum = 1, q1.popleft(), q1_quantum
        elif q2:
            level, chosen, quantum = 2, q2.popleft(), None
        else:
            next_arrival = procs[idx].arrival_time
            gantt_events.append(GanttEvent(pid="IDLE", start=current_time, end=next_arrival))
            current_time = next_arrival
            last_pid = None
            continue

        if last_pid is not None and last_pid != chosen.pid and context_switch_cost > 0:
            cs_end = current_time + context_switch_cost
            gantt_events.append(GanttEvent(pid="CS", start=current_time, end=cs_end))
            current_time = cs_end
            while idx < n and procs[idx].arrival_time <= current_time:
                q0.append(procs[idx])
                idx += 1

        if chosen.pid not in first_run_times:
            first_run_times[chosen.pid] = current_time

        run_time = chosen.remaining_time if quantum is None else min(quantum, chosen.remaining_time)
        end_time = current_time + run_time
        gantt_events.append(GanttEvent(pid=chosen.pid, start=current_time, end=end_time))

        chosen.remaining_time -= run_time
        current_time = end_time
        last_pid = chosen.pid

        while idx < n and procs[idx].arrival_time <= current_time:
            q0.append(procs[idx])
            idx += 1

        if chosen.remaining_time == 0:
            completion_times[chosen.pid] = current_time
            completed += 1
        elif level == 0:
            q1.append(chosen)
        else:
            q2.append(chosen)

    return _build_metrics(
        f"MLFQ (q0={q0_quantum}, q1={q1_quantum}, cs={context_switch_cost})",
        processes,
        completion_times,
        first_run_times,
        gantt_events,
    )