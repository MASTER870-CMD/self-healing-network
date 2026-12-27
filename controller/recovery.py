import subprocess


def run(namespace, *args):
    subprocess.run(["ip", "-n", namespace, "route", *args], check=True)


def failover():
    # forward path: R1 -> R3
    run("r1", "replace", "10.0.100.10", "via", "10.0.13.2", "metric", "50")
    # return path: server -> R3
    run("server", "replace", "10.0.1.0/30", "via", "10.0.34.1", "metric", "50")


def ensure_primary_routes():
    # "add" leaves an existing route alone, so it only fills in missing ones
    for ns, dest, via, extra in [
        ("r1", "10.0.100.10", "10.0.12.2", ["metric", "100"]),
        ("r2", "10.0.1.0/30", "10.0.12.1", []),
        ("r2", "10.0.100.10", "10.0.24.2", []),
        ("server", "10.0.1.0/30", "10.0.24.1", ["metric", "100"]),
        ("server", "10.0.12.0/30", "10.0.24.1", []),  # reply path for the probe
    ]:
        subprocess.run(["ip", "-n", ns, "route", "add", dest, "via", via, *extra],
                       capture_output=True)


def primary_ok():
    ensure_primary_routes()
    cmd = ["ip", "netns", "exec", "r1", "ping", "-I", "r1p",
           "-c", "1", "-W", "1", "10.0.100.10"]
    return subprocess.run(cmd, capture_output=True).returncode == 0


def failback():
    run("r1", "del", "10.0.100.10", "metric", "50")
    run("server", "del", "10.0.1.0/30", "metric", "50")
