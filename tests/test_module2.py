"""
Unit Tests for Module 2 (Round Robin & Priority Scheduling with Aging)
Owner: Dzifa Bichick
Verifies simulator outputs against hand-worked textbook/lecture calculations.
"""

from src.models import Process
from src.module2_rr_priority import run_round_robin, run_priority_aging


def test_round_robin_hand_worked():
    """
    Hand-worked Round Robin (q = 3):
      P1: Arrival = 0, Burst = 8
      P2: Arrival = 1, Burst = 4
      P3: Arrival = 2, Burst = 9
      P4: Arrival = 3, Burst = 5
    Gantt:
      [0-3] P1 (rem=5), [3-6] P2 (rem=1), [6-9] P3 (rem=6), [9-12] P4 (rem=2),
      [12-15] P1 (rem=2), [15-16] P2 (done), [16-19] P3 (rem=3), [19-21] P4 (done),
      [21-23] P1 (done), [23-26] P3 (done)
    Completion times: P1=23, P2=16, P3=26, P4=21
    Turnaround times: P1=23, P2=15, P3=24, P4=18 -> Avg TAT = 80 / 4 = 20.0
    Waiting times:    P1=15, P2=11, P3=15, P4=13 -> Avg WT  = 54 / 4 = 13.5
    """
    procs = [
        Process("P1", arrival_time=0, burst_time=8),
        Process("P2", arrival_time=1, burst_time=4),
        Process("P3", arrival_time=2, burst_time=9),
        Process("P4", arrival_time=3, burst_time=5),
    ]
    result = run_round_robin(procs, time_quantum=3)
    assert result.summary_metrics["avg_waiting_time"] == 13.5
    assert result.summary_metrics["avg_turnaround_time"] == 20.0


def test_priority_with_aging_prevents_starvation():
    """
    Hand-worked Priority + Aging (aging_interval = 4):
      P1: Arrival = 0, Burst = 6, Priority = 2
      P2: Arrival = 1, Burst = 4, Priority = 4 (low priority)
      P3: Arrival = 2, Burst = 4, Priority = 2
    At t=0: P1 runs [0-6].
    At t=6: P2 has waited 5 units -> boost = 5 // 4 = 1 -> effective priority = 4 - 1 = 3.
            P3 has waited 4 units -> boost = 4 // 4 = 1 -> effective priority = 2 - 1 = 1.
            P3 runs [6-10], then P2 runs [10-14].
    Completion times: P1=6, P3=10, P2=14 -> Avg TAT = (6 + 8 + 13) / 3 = 9.0
    """
    procs = [
        Process("P1", arrival_time=0, burst_time=6, priority=2),
        Process("P2", arrival_time=1, burst_time=4, priority=4),
        Process("P3", arrival_time=2, burst_time=4, priority=2),
    ]
    result = run_priority_aging(procs, aging_interval=4)
    assert result.summary_metrics["avg_turnaround_time"] == 9.0
    