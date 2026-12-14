import json
from typing import Tuple, List, Dict, Any
from src.models import Process


def load_workload(filepath: str) -> Tuple[List[Process], Dict[str, Any]]:
    """Loads process list and simulation parameters from a JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    processes = [
        Process(
            pid=p["pid"],
            arrival_time=int(p["arrival_time"]),
            burst_time=int(p["burst_time"]),
            priority=int(p.get("priority", 1)),
        )
        for p in data["processes"]
    ]

    config = {
        "description": data.get("description", ""),
        "default_quantum": int(data.get("default_quantum", 3)),
        "context_switch_cost": int(data.get("context_switch_cost", 0)),
        "aging_interval": int(data.get("aging_interval", 5)),
    }
    return processes, config