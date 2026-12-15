"""
Interactive CPU Scheduling Simulator Dashboard
Course: Operating Systems (OS200) - Valley View University (Group 17)
"""

import json
from pathlib import Path
import pandas as pd
import streamlit as st

from src.models import Process
from src.module1_basic import run_fcfs, run_sjf, run_srtf
from src.module2_rr_priority import run_round_robin, run_priority_aging
from src.module3_mlfq_cs import run_rr_with_context_switch, run_mlfq
from src.visualizer import plot_gantt_chart, plot_metrics_comparison

st.set_page_config(page_title="CPU Scheduling Simulator", layout="wide")
st.title("CPU Scheduling Algorithms Simulator")
st.caption("Valley View University — Operating Systems (OS200) Group 17")

# Sidebar: Dataset & Parameter Controls
st.sidebar.header("1. Select Workload Dataset")
dataset_files = {
    "Normal Workload": "data/normal_workload.json",
    "CPU-Bound Heavy (Convoy & Starvation)": "data/cpu_bound_heavy.json",
    "Edge Case (Idle Gaps & Ties)": "data/edge_case.json",
}
selected_label = st.sidebar.selectbox("Workload Preset", list(dataset_files.keys()))

with open(Path(dataset_files[selected_label]), "r", encoding="utf-8") as f:
    dataset = json.load(f)

st.info(f"**Dataset Description:** {dataset['description']}")

st.sidebar.header("2. Tune Scheduling Parameters")
time_quantum = st.sidebar.slider("Round Robin Time Quantum (q)", 1, 10, dataset.get("default_quantum", 3))
aging_interval = st.sidebar.slider("Priority Aging Interval", 1, 10, dataset.get("aging_interval", 4))
cs_cost = st.sidebar.slider("Context-Switch Cost (CS)", 0, 5, dataset.get("context_switch_cost", 1))
q0_quantum = st.sidebar.slider("MLFQ Queue 0 Quantum", 1, 6, 2)
q1_quantum = st.sidebar.slider("MLFQ Queue 1 Quantum", 2, 10, 4)

# Build Process objects
processes = [
    Process(
        pid=p["pid"],
        arrival_time=p["arrival_time"],
        burst_time=p["burst_time"],
        priority=p.get("priority", 1),
    )
    for p in dataset["processes"]
]

st.subheader("Input Process Table")
st.dataframe(pd.DataFrame(dataset["processes"]), use_container_width=True)

# Run all 7 scheduling algorithms
results = [
    run_fcfs(processes),
    run_sjf(processes),
    run_srtf(processes),
    run_round_robin(processes, time_quantum=time_quantum),
    run_priority_aging(processes, aging_interval=aging_interval),
    run_rr_with_context_switch(processes, time_quantum=time_quantum, context_switch_cost=cs_cost),
    run_mlfq(processes, q0_quantum=q0_quantum, q1_quantum=q1_quantum, context_switch_cost=cs_cost),
]

# Metrics Comparison Table & Bar Chart
st.subheader("Performance Metrics Comparison")
summary_rows = []
for r in results:
    m = r.summary_metrics
    summary_rows.append({
        "Algorithm": r.algorithm_name,
        "Avg Waiting Time": round(m["avg_waiting_time"], 2),
        "Avg Turnaround Time": round(m["avg_turnaround_time"], 2),
        "Avg Response Time": round(m.get("avg_response_time", 0.0), 2),
        "CPU Utilization (%)": round(m.get("cpu_utilization", 0.0), 1),
    })

st.dataframe(pd.DataFrame(summary_rows), use_container_width=True)
st.pyplot(plot_metrics_comparison(results))

# Gantt Charts Section
st.subheader("CPU Execution Gantt Charts")
selected_algo = st.selectbox(
    "Inspect Detailed Gantt Chart for:",
    [r.algorithm_name for r in results],
)
chosen_result = next(r for r in results if r.algorithm_name == selected_algo)
st.pyplot(plot_gantt_chart(chosen_result))