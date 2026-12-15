from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 1
    remaining_time: int = field(init=False)

    def __post_init__(self):
        self.remaining_time = self.burst_time

@dataclass
class GanttEvent:
    pid: str          # Process ID, "IDLE", or "CS" (Context Switch)
    start: int
    end: int

@dataclass
class SimulationResult:
    algorithm_name: str
    gantt_events: List[GanttEvent]
    process_metrics: List[Dict[str, Any]]
    summary_metrics: Dict[str, float]