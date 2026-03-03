import sys
from datetime import datetime
from application import use_cases

class CLIController:
    def __init__(self):
        self.all_runners = []
        self.selected_group = []
        self.active_workout = None
        self.events_path = "data/events.csv"
        self.results_path = "data/results.csv"

    def run(self):
        print("=== Athlete Tracker CLI ===")
        menu = (
            "\n1 [path]: Load CSV"
            "\n2 [nfc]: Add to group"
            "\n3: Group Start (Clears old events & starts recording)"
            "\n4 [rfid]: Finish Lap/Start Rest"
            "\n5 [nfc]: Start Next Interval"
            "\n6: Show Resting (Sorted)"
            "\n7: Show Running"
            "\n8: Exit and Save Results"
            # "\n9: Run E2E Simulation (Homework Assignment)"
        )
        
        while True:
            print(menu)
            user_input = input("\n> ").strip().split(maxsplit=1)
            if not user_input: continue
            
            cmd = user_input[0]
            arg = user_input[1] if len(user_input) > 1 else ""

            if cmd == "1":
                path = arg if arg else "data/runners.csv"
                self.all_runners = use_cases.load_roster_from_csv(path)
                print(f"Loaded {len(self.all_runners)} athletes.")

            elif cmd == "2":
                runner = use_cases.find_runner_by_nfc(self.all_runners, arg)
                if runner:
                    self.selected_group.append(runner)
                    print(f"Added {runner.name}.")
                else:
                    print("Runner not found.")

            elif cmd == "3":
                if not self.selected_group:
                    print("No athletes in group. Use command 2 first.")
                    continue
                
                now_dt = datetime.now()
                
                # 如果是首次启动创建workout，否则合并新增人员到现有workout中
                if not self.active_workout:
                    self.active_workout = use_cases.create_workout(self.selected_group)
                    use_cases.clear_events_log(self.events_path)
                else:
                    for r in self.selected_group:
                        if r.rfid_tag_id not in self.active_workout.runner_states:
                            self.active_workout.runners.append(r)
                            self.active_workout.runner_states[r.rfid_tag_id] = self.active_workout._build_runner_state(r, "IDLE")

                use_cases.trigger_group_start(self.active_workout, now_dt)
                
                # --- Real-Time Persistence (Logging to events.csv) ---
                group_tags = [r.nfc_tag_id for r in self.selected_group if r.nfc_tag_id]
                use_cases.log_interactive_event(self.events_path, ["GROUP"] + group_tags)
                use_cases.log_interactive_event(self.events_path, ["START", use_cases.dt_to_epoch_ms(now_dt)])
                
                print("Group start! Everyone is running. (Events logged to CSV)")

            elif cmd == "4":
                now_dt = datetime.now()
                ok, msg = use_cases.handle_rfid_event(self.active_workout, arg, now_dt)
                print(msg)
                
                # Log if successful
                if ok:
                    use_cases.log_interactive_event(self.events_path, [arg, use_cases.dt_to_epoch_ms(now_dt)])

            elif cmd == "5":
                now_dt = datetime.now()
                
                # 核心修复：如果是开跑前有人用 NFC 抢跑，则利用现有的组员直接初始化 workout
                if not self.active_workout:
                    self.active_workout = use_cases.create_workout(self.selected_group)
                    use_cases.clear_events_log(self.events_path)

                ok, msg = use_cases.handle_nfc_event(self.active_workout, arg, self.all_runners, now_dt)
                print(msg)
                
                # Log if successful
                if ok:
                    use_cases.log_interactive_event(self.events_path, [arg, use_cases.dt_to_epoch_ms(now_dt)])

            elif cmd == "6":
                resting = use_cases.get_resting_runners(self.active_workout)
                print("--- Resting Runners (Sorted by time left) ---")
                if not resting: print("None")
                for line in resting: print(line)

            elif cmd == "7":
                running = use_cases.get_running_runners(self.active_workout)
                print(f"Running athletes: {', '.join(running) if running else 'None'}")

            elif cmd == "8":
                if self.active_workout:
                    ok, msg = use_cases.export_workout_summary(self.active_workout, self.results_path)
                    if ok:
                        print(f"Workout summary successfully saved to {self.results_path}!")
                    else:
                        print(f"Failed to save results: {msg}")
                else:
                    print("No active workout to save.")
                print("Exiting...")
                sys.exit(0)
                
            # elif cmd == "9":
            #     print(f"Running simulation with {self.events_path} -> {self.results_path}...")
            #     runners_path = "data/runners.csv"
            #     ok, msg = use_cases.run_simulation(runners_path, self.events_path, self.results_path)
            #     print(msg)