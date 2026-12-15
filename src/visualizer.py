"""
Visualization Utilities for CPU Scheduling Simulator
Course: Operating Systems (OS200) - Valley View University (Group 17)
"""

from typing import List
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from src.models import SimulationResult


def plot_gantt_chart(result: SimulationResult) -> plt.Figure:
    """
    Renders a horizontal Gantt chart from a SimulationResult's gantt_chart events.
    Distinct colors are assigned to each PID, with light gray for IDLE and dark slate for CS.
    """
    fig, ax = plt.subplots(figsize=(11, 2.8))

    events = result.gantt_chart
    if not events:
        ax.text(0.5, 0.5, "No execution events recorded.", ha="center", va="center")
        return fig

    # Collect unique process IDs (excluding IDLE and CS) for consistent color mapping
    unique_pids = sorted({e.pid for e in events if e.pid not in ("IDLE", "CS")})
    cmap = plt.get_cmap("tab10")
    pid_colors = {pid: cmap(i % 10) for i, pid in enumerate(unique_pids)}
    pid_colors["IDLE"] = "#E0E0E0"
    pid_colors["CS"] = "#37474F"

    for event in events:
        duration = event.end_time - event.start_time
        if duration <= 0:
            continue

        color = pid_colors.get(event.pid, "#90A4AE")
        ax.barh(
            y=0,
            width=duration,
            left=event.start_time,
            height=0.55,
            color=color,
            edgecolor="black",
            linewidth=0.8,
        )

        # Label the block if wide enough to remain legible
        text_color = "white" if event.pid == "CS" else "black"
        if duration >= 1:
            ax.text(
                x=event.start_time + duration / 2,
                y=0,
                s=event.pid,
                ha="center",
                va="center",
                color=text_color,
                fontsize=9,
                fontweight="bold",
            )

    # Configure axes and tick marks at event boundaries
    boundary_ticks = sorted({0} | {e.start_time for e in events} | {e.end_time for e in events})
    ax.set_xticks(boundary_ticks)
    ax.set_yticks([])
    ax.set_xlim(0, max(e.end_time for e in events))
    ax.set_ylim(-0.6, 0.7)
    ax.set_xlabel("Time Units")
    ax.set_title(f"CPU Execution Gantt Chart — {result.algorithm_name}", fontweight="bold", pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    # Build legend for PIDs, IDLE, and Context Switch (CS) blocks present in the chart
    present_labels = [pid for pid in unique_pids]
    if any(e.pid == "IDLE" for e in events):
        present_labels.append("IDLE")
    if any(e.pid == "CS" for e in events):
        present_labels.append("CS")

    legend_handles = [
        mpatches.Patch(facecolor=pid_colors[label], edgecolor="black", label=label)
        for label in present_labels
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper right",
        ncol=min(len(legend_handles), 6),
        fontsize=8,
        framealpha=0.9,
    )

    fig.tight_layout()
    return fig


def plot_metrics_comparison(results: List[SimulationResult]) -> plt.Figure:
    """
    Renders a grouped bar chart comparing Average Waiting Time, Average Turnaround Time,
    and Average Response Time across all simulated scheduling algorithms.
    """
    fig, ax = plt.subplots(figsize=(11, 4.5))

    algorithms = [r.algorithm_name for r in results]
    avg_wait = [r.summary_metrics.get("avg_waiting_time", 0.0) for r in results]
    avg_turnaround = [r.summary_metrics.get("avg_turnaround_time", 0.0) for r in results]
    avg_response = [r.summary_metrics.get("avg_response_time", 0.0) for r in results]

    x = np.arange(len(algorithms))
    width = 0.25

    rects1 = ax.bar(x - width, avg_wait, width, label="Avg Waiting Time", color="#42A5F5", edgecolor="black")
    rects2 = ax.bar(x, avg_turnaround, width, label="Avg Turnaround Time", color="#66BB6A", edgecolor="black")
    rects3 = ax.bar(x + width, avg_response, width, label="Avg Response Time", color="#FFA726", edgecolor="black")

    ax.set_ylabel("Time Units")
    ax.set_title("Scheduling Algorithms Performance Comparison", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(algorithms, rotation=20, ha="right", fontsize=9)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for rects in (rects1, rects2, rects3):
        ax.bar_label(rects, fmt="%.1f", padding=2, fontsize=8)

    fig.tight_layout()
    return fig