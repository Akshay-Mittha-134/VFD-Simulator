import subprocess
import sys
import time
import os

# Files to run
SCRIPTS = [
    "vfd_simulator.py",
    "energy_estimator.py",
    "pm_advanced.py"
]

processes = []

def run_script(script_name):
    """
    Launch a Python script as a subprocess.
    Uses 'python' or 'python3' automatically.
    """
    try:
        print(f"\n>>> Starting {script_name} ...")
        p = subprocess.Popen(
            [sys.executable, script_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        return p
    except Exception as e:
        print(f"Error launching {script_name}: {e}")
        return None

def stream_output(process, script_name):
    """Continuously print script output."""
    for line in process.stdout:
        print(f"[{script_name}] {line}", end="")

def main():
    print("======= VFD IoT Advanced System — RUN ALL =======\n")

    # Start all scripts
    for script in SCRIPTS:
        if not os.path.exists(script):
            print(f"❌ ERROR: {script} not found")
            continue
        p = run_script(script)
        if p:
            processes.append((p, script))

    print("\nAll processes are running...")
    print("Press CTRL + C to stop all.\n")

    # Stream outputs from all scripts
    try:
        while True:
            for p, script in processes:
                if p.poll() is not None:
                    print(f"\n❌ Process {script} stopped!")
                    processes.remove((p, script))
                else:
                    # Read a small chunk of output without blocking
                    try:
                        line = p.stdout.readline()
                        if line:
                            print(f"[{script}] {line}", end="")
                    except:
                        pass

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\nStopping all processes...")

        for p, script in processes:
            p.terminate()
            print(f"Stopped {script}")

        print("\nAll processes terminated. Goodbye!\n")


if __name__ == "__main__":
    main()
