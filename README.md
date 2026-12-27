# Self-Healing Network

A Python controller that detects a network path failure, reroutes traffic
through a backup router, and switches back when the primary path is stable.
Built with Linux network namespaces.

## Architecture

```mermaid
flowchart LR
    C["Client<br/>10.0.1.2"] --- R1["R1"]
    R1 ---|"Primary 10.0.12.0/30"| R2["R2"]
    R2 ---|"10.0.24.0/30"| S["Server<br/>10.0.100.10"]
    R1 -.-|"Backup 10.0.13.0/30"| R3["R3"]
    R3 -.-|"10.0.34.0/30"| S
```

## IP addresses

| Link | Side A | Side B |
|---|---|---|
| Client - R1 | 10.0.1.2 (c1) | 10.0.1.1 (r1c) |
| R1 - R2 | 10.0.12.1 (r1p) | 10.0.12.2 (r2p) |
| R1 - R3 | 10.0.13.1 (r1b) | 10.0.13.2 (r3p) |
| R2 - Server | 10.0.24.1 (r2s) | 10.0.24.2 (ss2) |
| R3 - Server | 10.0.34.1 (r3s) | 10.0.34.2 (ss3) |

## How it works

```mermaid
flowchart TD
    A[Start on primary path] --> B{Client can ping server?}
    B -->|Yes| B
    B -->|3 failures in a row| C[Fail over to R3]
    C --> D[Restore missing primary routes]
    D --> E{Primary probe OK?}
    E -->|No| D
    E -->|5 successes in a row| F[Remove backup override]
    F --> B
```

- **Detect:** pings from the client every few seconds.
- **Heal:** adds metric 50 routes through R3 on R1 (forward) and the server (return).
- **Recover:** probes through R2 from R1, then removes the metric 50 routes.

## Setup

Requires Linux, root access, iproute2, ping and Python 3.

**Warning:** `setup.sh` deletes and recreates namespaces named
client, r1, r2, r3 and server.

```bash
sudo bash setup.sh
sudo python3 controller/main.py
```

## Break it and watch it heal

Run these in a second terminal.

**Test 1: link failure**

```bash
sudo ip -n r1 link set r1p down
# wait for "Switched to backup path"
sudo ip -n r1 link set r1p up
```

**Test 2: silent failure (links stay UP, traffic is dropped)**

```bash
sudo ip -n r2 route replace blackhole 10.0.100.10/32
# wait for "Switched to backup path"
sudo ip -n r2 route replace 10.0.100.10 via 10.0.24.2
```

## Sample output

```
07:57:11 Controller started
07:57:28 Connectivity is DOWN
07:57:28 Switched to backup path via R3
07:57:45 Primary path stable, switched back to R2
```

## Project structure

```
controller/main.py       decision loop
controller/monitor.py    health check and logging
controller/recovery.py   failover, probe and failback
tests/test_recovery.py   unit tests
setup.sh                 builds the lab
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Limitations

- Does not check the backup path's health separately.
- If stopped while on backup, the metric 50 routes remain.
- Designed for this lab topology, with fixed addresses.

## Screenshot

### Failover and failback
![Failback](screenshots/3-failback.png)

### Link failure test
![Link failure test](screenshots/4-link-failure-test.png)

### Fresh lab setup
![Setup](screenshots/5-fresh-lab-setup.png)
