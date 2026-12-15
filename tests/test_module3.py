"""
Unit Tests for Module 3 (MLFQ & Context-Switch Cost)
Owner: <SAMUEL ASOMANING>
Verifies simulator outputs against hand-worked textbook/lecture calculations.
"""

from src.models import Process
from src.module3_mlfq_cs import run_rr_with_context_switch, run_mlfq


def test_rr_with_context_switch_hand_worked():
    """
    Hand-worked Round Robin (q = 3, context_switch_cost = 1):
      P1: Arrival = 0, Burst = 5
      P2: Arrival = 0, Burst = 4
    Gantt:
      [0-3]  P1 runs 3 (rem=2)
      [3-4]  CS (1 unit)
      [4-7]  P2 runs 3 (rem=1)
      [7-8]  CS (1 unit)
      [8-10] P1 finishes 2 -> CT(P1) = 10
      [10-11] CS (1 unit)
      [11-12] P2 finishes 1 -> CT(P2) = 12
    Turnaround times: P1 = 10, P2 = 12 -> Avg TAT = 11.0
    Waiting times:    P1 = 5,  P2 = 8  -> Avg WT  = 6.5
    """
    procs = [
        Process("P1", arrival_time=0, burst_time=5),
        Process("P2", arrival_time=0, burst_time=4),
    ]
    result = run_rr_with_context_switch(procs, time_quantum=3, context_switch_cost=1)
    assert result.summary_metrics["avg_turnaround_time"] == 11.0
    assert result.summary_metrics["avg_waiting_time"] == 6.5


def test_mlfq_demotion_hand_worked():
    """
    Hand-worked 3-Level MLFQ (q0 = 2, q1 = 4, q2 = FCFS, cs = 0):
      P1: Arrival = 0, Burst = 7
      P2: Arrival = 1, Burst = 2
    Gantt:
      [0-2] P1 runs in Q0 for 2 (rem=5) -> demoted to Q1
      [2-4] P2 arrived at t=1 in Q0, runs for 2 (rem=0) -> CT(P2) = 4
      [4-8] P1 runs in Q1 for 4 (rem=1) -> demoted to Q2
      [8-9] P1 finishes in Q2 for 1 -> CT(P1) = 9
    Turnaround times: P1 = 9, P2 = 3 -> Avg TAT = 6.0
    """
    procs = [
        Process("P1", arrival_time=0, burst_time=7),
        Process("P2", arrival_time=1, burst_time=2),
    ]
    result = run_mlfq(procs, q0_quantum=2, q1_quantum=4, context_switch_cost=0)
    assert result.summary_metrics["avg_turnaround_time"] == 6.0