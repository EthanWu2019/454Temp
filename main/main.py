import sys
import os

# Automatically find the project root (the folder containing 'controller', 'data', etc.)
# This ensures imports work even if the script is inside the 'main/' subdirectory
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from controller.cli_controller import CLIController

def main():
    controller = CLIController()
    try:
        # Start the CLI loop
        controller.run()
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
        sys.exit(0)

if __name__ == "__main__":
    main()