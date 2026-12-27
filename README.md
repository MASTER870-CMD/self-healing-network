# Self-Healing Network

A Python controller that detects path failures in a Linux network namespace lab
and reroutes traffic automatically.

## Topology
```
client - R1 - R2 (primary) - server
         R1 - R3 (backup)  - server
```

## Behaviour
- Fails over to R3 after 3 failed pings in a row
- Probes the primary path while on backup
- Restores missing primary routes
- Fails back after 5 successful probes in a row

## Run
Build the lab first with `sudo bash setup.sh`.

    sudo ip netns exec r1 sysctl -w net.ipv4.conf.all.rp_filter=2
    sudo python3 controller/main.py

## Test
    python3 -m unittest discover -s tests -v
