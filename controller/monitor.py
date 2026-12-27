import subprocess
import time
from datetime import datetime
from pathlib import Path

TARGET = "10.0.100.10"
THRESHOLD = 3  # results in a row needed to change state
LOG = Path(__file__).resolve().parent.parent / "logs" / "incidents.log"


def ping():
    cmd = ["ip", "netns", "exec", "client", "ping", "-c", "1", "-W", "1", TARGET]
    return subprocess.run(cmd, capture_output=True).returncode == 0


def log(message):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}"
    print(line)
    with LOG.open("a") as f:
        f.write(line + "\n")


def main():
    state, count = "UP", 0
    log("Monitor started")
    while True:
        ok = ping()
        observed = "UP" if ok else "DOWN"
        count = count + 1 if observed != state else 0
        print(f"ping={'ok' if ok else 'FAIL'} state={state} count={count}")
        if count >= THRESHOLD:
            state, count = observed, 0
            log(f"Connectivity is {state}")
        time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Monitor stopped")
