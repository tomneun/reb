import os
import sys
import subprocess
import argparse
import time
import signal

PID_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.pid")
AGENT_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agent.py")

def get_pid():
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                return int(f.read().strip())
        except (ValueError, OSError):
            return None
    return None

def is_running(pid):
    if pid is None:
        return False
    try:
        # Check if process exists
        if os.name == 'nt':
            # Windows: OpenProcess/GetExitCodeProcess is complex in pure python without ctypes/psutil
            # Using tasklist is a simple fallback
            output = subprocess.check_output(f'tasklist /FI "PID eq {pid}"', shell=True).decode()
            return str(pid) in output
        else:
            # POSIX
            os.kill(pid, 0)
            return True
    except (OSError, subprocess.CalledProcessError):
        return False

def start():
    pid = get_pid()
    if is_running(pid):
        print(f"Agent is already running (PID: {pid})")
        return

    print("Starting RebelCore Builder Agent...")
    
    if os.name == 'nt':
        # Windows: Create new console so it survives
        process = subprocess.Popen(
            [sys.executable, AGENT_SCRIPT],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
    else:
        # Linux/Unix: nohup equivalent
        process = subprocess.Popen(
            [sys.executable, AGENT_SCRIPT],
            stdout=open('agent.log', 'a'),
            stderr=subprocess.STDOUT,
            start_new_session=True
        )

    with open(PID_FILE, 'w') as f:
        f.write(str(process.pid))
    
    print(f"Agent started with PID: {process.pid}")

def stop():
    pid = get_pid()
    if not is_running(pid):
        print("Agent is not running.")
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
        return

    print(f"Stopping agent (PID: {pid})...")
    try:
        if os.name == 'nt':
            subprocess.run(f"taskkill /F /PID {pid}", shell=True)
        else:
            os.kill(pid, signal.SIGTERM)
    except Exception as e:
        print(f"Error stopping process: {e}")
    
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    print("Agent stopped.")

def status():
    pid = get_pid()
    if is_running(pid):
        print(f"Status: RUNNING (PID: {pid})")
    else:
        print("Status: STOPPED")
        if os.path.exists(PID_FILE):
            # Cleanup stale pid file
            os.remove(PID_FILE)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RebelCore Agent Manager")
    parser.add_argument("action", choices=["start", "stop", "status", "restart"], help="Action to perform")
    
    args = parser.parse_args()
    
    if args.action == "start":
        start()
    elif args.action == "stop":
        stop()
    elif args.action == "restart":
        stop()
        time.sleep(1)
        start()
    elif args.action == "status":
        status()
