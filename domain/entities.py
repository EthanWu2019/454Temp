from domain.validators import validate_workout_config
from datetime import timedelta, datetime

class Runner:
    def __init__(self, first_name, last_name, nfc_tag_id, rfid_tag_id, email=""):
        self.first_name = first_name
        self.last_name = last_name
        self.name = f"{first_name} {last_name}".strip()
        self.nfc_tag_id = nfc_tag_id
        self.rfid_tag_id = rfid_tag_id
        self.email = email

class WorkoutConfiguration:
    def __init__(self, distance, rest_time, lap_count):
        self.distance = distance
        self.rest_time = rest_time
        self.lap_count = lap_count
        if not validate_workout_config(distance, rest_time, lap_count):
            raise ValueError("Invalid workout configuration")

class Workout:
    def __init__(self, configuration, runners):
        self.configuration = configuration
        self.runners = list(runners)
        self.start_time = None
        self.runner_states = {}
        
        for r in runners:
            self.runner_states[r.rfid_tag_id] = self._build_runner_state(r, "IDLE")

    def _build_runner_state(self, runner, status):
        return {
            "runner": runner,
            "laps": 0,
            "last_time": None,
            "status": status,
            "intervals": [], 
            "rests": []      
        }

    def start(self, start_time_dt):
        self.start_time = start_time_dt

    def start_group(self, start_time_dt):
        self.start(start_time_dt)
        for state in self.runner_states.values():
            # 这里增加了判断：只有处于 IDLE 的人才起跑，防止覆盖已通过选项5起跑的人
            if state["status"] == "IDLE":
                state["status"] = "RUNNING"
                state["last_time"] = start_time_dt

    def start_next_interval_by_nfc(self, nfc_tag_id, timestamp_dt=None):
        if timestamp_dt is None: timestamp_dt = datetime.now()
        
        for state in self.runner_states.values():
            if state["runner"].nfc_tag_id == nfc_tag_id:
                if state["status"] == "RUNNING":
                    return False, f"{state['runner'].name} is already running."
                
                if state["status"] == "RESTING" and state["last_time"]:
                    rest_duration = (timestamp_dt - state["last_time"]).total_seconds()
                    state["rests"].append(rest_duration)
                    
                state["status"] = "RUNNING"
                state["last_time"] = timestamp_dt
                return True, f"{state['runner'].name} started next interval!"
        return False, "NFC tag not found"

    def add_runner_mid_workout(self, runner, timestamp_dt=None):
        if timestamp_dt is None: timestamp_dt = datetime.now()
        
        if runner.rfid_tag_id in self.runner_states:
            return False, f"{runner.name} is already in the workout."
            
        self.runners.append(runner)
        state = self._build_runner_state(runner, "RUNNING")
        state["last_time"] = timestamp_dt
        self.runner_states[runner.rfid_tag_id] = state
        return True, f"{runner.name} joined workout and started running!"

    def record_lap(self, rfid_tag_id, timestamp_dt=None):
        if timestamp_dt is None: timestamp_dt = datetime.now()
        
        if rfid_tag_id in self.runner_states:
            state = self.runner_states[rfid_tag_id]
            
            if state["status"] == "RUNNING" and state["last_time"]:
                interval_duration = (timestamp_dt - state["last_time"]).total_seconds()
                state["intervals"].append(interval_duration)
                
            state["laps"] += 1
            state["last_time"] = timestamp_dt
            state["status"] = "RESTING" 
            return True, f"Lap {state['laps']} recorded for {state['runner'].name}"
        return False, "Unknown RFID tag"