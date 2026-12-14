"""
Unit Tests for Module 1 (FCFS, SJF, SRTF)
Owner: Sadik Danbaro
Verifies simulator outputs against hand-worked textbook/lecture calculations.
"""

from src.models import Process
from src.module1_basic import run_fcfs, run_sjf, run_srtf


def _sample_lecture_processes():
    """
    Classic 4-process hand-worked example:
      P1: Arrival = 0, Burst = 8
      P2: Arrival = 1, Burst = 4
      P3: Arrival = 2, Burst = 9
      P4: Arrival = 3, Burst = 5
    """
    return [
        Process("P1", arrival_time=0, burst_time=8),
        Process("P2", arrival_time=1, burst_time=4),
        Process("P3", arrival_time=2, burst_time=9),
        Process("P4", arrival_time=3, burst_time=5),
    ]


def test_fcfs_hand_worked():
    # Hand-worked FCFS:
    # Execution order: P1 [0-8], P2 [8-12], P3 [12-21], P4 [21-26]
    # Waiting times: P1=0, P2=7, P3=10, P4=18 -> Avg WT = 35 / 4 = 8.75
    # Turnaround times: P1=8, P2=11, P3=19, P4=23 -> Avg TAT = 61 / 4 = 15.25
    result = run_fcfs(_sample_lecture_processes())
    assert result.summary_metrics["avg_waiting_time"] == 8.75
    assert result.summary_metrics["avg_turnaround_time"] == 15.25
    assert result.summary_metrics["cpu_utilization"] == 100.0


def test_sjf_non_preemptive_hand_worked():
    # Hand-worked Non-Preemptive SJF:
    # t=0: P1 arrives and runs to completion [0-8]
    # t=8: P2(4), P4(5), P3(9) are ready -> P2 [8-12], P4 [12-17], P3 [17-26]
    # Waiting times: P1=0, P2=7, P4=9, P3=15 -> Avg WT = 31 / 4 = 7.75
    result = run_sjf(_sample_lecture_processes())
    assert result.summary_metrics["avg_waiting_time"] == 7.75
    assert result.summary_metrics["avg_turnaround_time"] == 14.25


def test_srtf_preemptive_hand_worked():
    # Hand-worked Preemptive SRTF:
    # [0-1] P1 (rem=7) -> P2 arrives(4) < 7, preempts!
    # [1-5] P2 finishes -> P4(5) < P1(7) < P3(9)
    # [5-10] P4 finishes -> P1(7) < P3(9)
    # [10-17] P1 finishes -> P3(9) runs [17-26]
    # Waiting times: P1=9, P2=0, P3=15, P4=2 -> Avg WT = 26 / 4 = 6.50
    result = run_srtf(_sample_lecture_processes())
    assert result.summary_metrics["avg_waiting_time"] == 6.50
    assert result.summary_metrics["avg_turnaround_time"] == 13.00