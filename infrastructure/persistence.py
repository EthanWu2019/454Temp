import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional, Tuple

@dataclass(frozen=True)
class RunnerResultRow:
    runner_id: str
    runner_name: str
    laps: int
    last_lap_time: Optional[datetime]

def _format_time(t: Optional[datetime]) -> str:
    return t.strftime("%H:%M:%S") if t else ""

def _extract_rows_from_workout(workout) -> Iterable[RunnerResultRow]:
    states = list(getattr(workout, "runner_states", {}).values())
    states.sort(key=lambda s: getattr(s.get("runner"), "name", ""))

    for state in states:
        runner = state.get("runner")
        rfid = getattr(runner, "rfid_tag_id", None) if runner else None
        nfc = getattr(runner, "nfc_tag_id", None) if runner else None
        name = getattr(runner, "name", "") if runner else ""
        runner_id = str(rfid or nfc or name or "unknown")

        yield RunnerResultRow(
            runner_id=runner_id,
            runner_name=name or "Unknown",
            laps=int(state.get("laps", 0)),
            last_lap_time=state.get("last_time"),
        )

def save_workout_result(workout, file_path: str = "results.csv") -> Tuple[bool, Optional[str]]:
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        file_exists = path.exists()
        fieldnames = ["timestamp", "runner_id", "runner_name", "laps", "last_lap_time"]
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            for row in _extract_rows_from_workout(workout):
                writer.writerow({
                    "timestamp": ts,
                    "runner_id": row.runner_id,
                    "runner_name": row.runner_name,
                    "laps": row.laps,
                    "last_lap_time": _format_time(row.last_lap_time),
                })
        return True, None
    except Exception as e:
        return False, str(e)

def clear_csv_file(file_path: str) -> bool:
    """Clears the file contents (useful for starting a new fresh event log)."""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            pass 
        return True
    except Exception:
        return False

def append_simulation_event(file_path: str, event_list: list) -> Tuple[bool, Optional[str]]:
    """Appends a single real-time event to the events CSV."""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(event_list)
        return True, None
    except Exception as e:
        return False, str(e)

def export_workout_summary(workout, file_path: str = "results.csv") -> Tuple[bool, Optional[str]]:
    """Generates the dynamic summary required by the simulation assignment."""
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        states = list(getattr(workout, "runner_states", {}).values())
        if not states: return False, "No workout data to save."

        # Find the maximum number of intervals to dynamically build header
        max_intervals = max([len(state.get("intervals", [])) for state in states])
        
        header = ["runner name"]
        for i in range(1, max_intervals + 1):
            header.append(f"interval {i} duration")
            header.append(f"rest {i} duration")

        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            
            states.sort(key=lambda s: getattr(s.get("runner"), "name", ""))
            
            for state in states:
                runner_name = getattr(state.get("runner"), "name", "Unknown")
                intervals = state.get("intervals", [])
                rests = state.get("rests", [])
                
                row_data = [runner_name]
                for i in range(max_intervals):
                    int_val = str(intervals[i]) if i < len(intervals) else ""
                    rest_val = str(rests[i]) if i < len(rests) else ""
                    row_data.append(int_val)
                    row_data.append(rest_val)
                
                writer.writerow(row_data)

        return True, None
    except Exception as e:
        return False, str(e)