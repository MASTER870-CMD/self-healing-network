import time

from monitor import ping, log
from recovery import failover, failback, primary_ok


def main():
    on_backup, count = False, 0
    log("Controller started")
    while True:
        if not on_backup:
            count = 0 if ping() else count + 1
            if count >= 3:
                log("Connectivity is DOWN")
                failover()
                on_backup, count = True, 0
                log("Switched to backup path via R3")
        else:
            count = count + 1 if primary_ok() else 0
            if count >= 5:
                failback()
                on_backup, count = False, 0
                log("Primary path stable, switched back to R2")
        time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Controller stopped")
