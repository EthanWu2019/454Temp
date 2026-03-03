from datetime import datetime, timedelta
from domain.entities import Runner, Workout, WorkoutConfiguration
from infrastructure.file_parser import parse_runners_from_csv, parse_events_csv, epoch_ms_to_datetime
from infrastructure.persistence import export_workout_summary, append_simulation_event, clear_csv_file

# --- New Real-Time Logging Helpers ---
def clear_events_log(file_path: str):
    clear_csv_file(file_path)

def log_interactive_event(file_path: str, event_list: list):
    append_simulation_event(file_path, event_list)

def dt_to_epoch_ms(dt: datetime) -> int:
    """Converts a python datetime to milliseconds since Unix Epoch."""
    return int(dt.timestamp() * 1000)
# -------------------------------------

def load_roster_from_csv(file_path):
    data = parse_runners_from_csv(file_path)
    return [Runner(d.get('first_name',''), d.get('last_name',''), d.get('nfc_tag_id'), d.get('rfid_tag_id'), d.get('email')) for d in data]

def find_runner_by_nfc(runners, nfc_tag_id):
    for runner in runners:
        if runner.nfc_tag_id == nfc_tag_id:
            return runner
    return None

def find_runner_by_rfid(runners, rfid_tag_id):
    for runner in runners:
        if runner.rfid_tag_id == rfid_tag_id:
            return runner
    return None

def create_workout(runners, distance=400, rest_time=60, lap_count=1):
    config = WorkoutConfiguration(distance, rest_time, lap_count)
    return Workout(config, runners)

def trigger_group_start(workout, start_time_dt=None):
    if not workout: return False
    if not start_time_dt: start_time_dt = datetime.now()
    workout.start_group(start_time_dt)
    return True

def handle_rfid_event(workout, rfid_tag_id, timestamp_dt=None):
    if not workout: return False, "No active workout"
    if not timestamp_dt: timestamp_dt = datetime.now()
    return workout.record_lap(rfid_tag_id, timestamp_dt)

def handle_nfc_event(workout, nfc_tag_id, all_runners=None, timestamp_dt=None):
    if not workout: return False, "No active workout"
    if not timestamp_dt: timestamp_dt = datetime.now()

    ok, msg = workout.start_next_interval_by_nfc(nfc_tag_id, timestamp_dt)
    if ok: return ok, msg
    if msg != "NFC tag not found": return False, msg

    if all_runners is None: return False, "NFC tag not found"

    runner = find_runner_by_nfc(all_runners, nfc_tag_id)
    if not runner: return False, "NFC tag not found"

    return workout.add_runner_mid_workout(runner, timestamp_dt)

def get_resting_runners(workout):
    if not workout: return []
    now = datetime.now()
    resting_info = []
    for state in workout.runner_states.values():
        if state["status"] == "RESTING":
            if state["last_time"] is None: continue
            rest_end = state["last_time"] + timedelta(seconds=workout.configuration.rest_time)
            remaining = (rest_end - now).total_seconds()
            display_time = max(0, int(remaining))
            status_text = "SHOULD BE RUNNING" if remaining <= 0 else f"{display_time}s left"
            resting_info.append({
                "remaining": remaining,
                "display": f"{state['runner'].name} ({status_text})"
            })
    resting_info.sort(key=lambda item: item["remaining"])
    return [item["display"] for item in resting_info]

def get_running_runners(workout):
    if not workout: return []
    running = []
    for state in workout.runner_states.values():
        if state["status"] == "RUNNING":
            running.append(state["runner"].name)
    return running

def run_simulation(runners_file, events_file, results_file):
    all_runners = load_roster_from_csv(runners_file)
    events = parse_events_csv(events_file)
    if not events:
        return False, "No events found to simulate."

    active_workout = None

    for evt in events:
        event_type = evt[0]

        if event_type == "GROUP":
            tags = evt[1:]
            group = []
            for tag in tags:
                r = find_runner_by_nfc(all_runners, tag)
                if r: group.append(r)
            
            # 支持对已经存在的 active_workout 进行人员追加（兼容先被NFC创建的情况）
            if not active_workout:
                active_workout = create_workout(group)
            else:
                for r in group:
                    if r.rfid_tag_id not in active_workout.runner_states:
                        active_workout.runners.append(r)
                        active_workout.runner_states[r.rfid_tag_id] = active_workout._build_runner_state(r, "IDLE")

        elif event_type == "START":
            if active_workout:
                ts = epoch_ms_to_datetime(evt[1])
                trigger_group_start(active_workout, ts)

        else:
            tag_id = evt[0]
            ts = epoch_ms_to_datetime(evt[1])
            
            # 如果遇到个人打卡日志但 workout 还没建，自动补全一个空的
            if not active_workout:
                active_workout = create_workout([])
                
            if find_runner_by_rfid(all_runners, tag_id):
                handle_rfid_event(active_workout, tag_id, ts)
            else:
                handle_nfc_event(active_workout, tag_id, all_runners, ts)

    if active_workout:
        ok, msg = export_workout_summary(active_workout, results_file)
        if ok: return True, f"Simulation completed. Saved to {results_file}"
        else: return False, f"Failed to save simulation: {msg}"
    
    return False, "No workout was created during simulation."