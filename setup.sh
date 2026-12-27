#!/bin/bash
set -e

for ns in client r1 r2 r3 server; do
    ip netns del $ns 2>/dev/null || true
    ip netns add $ns
    ip -n $ns link set lo up
    ip netns exec $ns sysctl -qw net.ipv4.conf.all.rp_filter=2
done
for ns in r1 r2 r3; do
    ip netns exec $ns sysctl -qw net.ipv4.ip_forward=1
done

# link NS1 IF1 IP1 NS2 IF2 IP2
link() {
    ip link add $2 netns $1 type veth peer name $5 netns $4
    ip -n $1 addr add $3/30 dev $2
    ip -n $4 addr add $6/30 dev $5
    ip -n $1 link set $2 up
    ip -n $4 link set $5 up
}

link client c1  10.0.1.2  r1     r1c 10.0.1.1
link r1     r1p 10.0.12.1 r2     r2p 10.0.12.2
link r1     r1b 10.0.13.1 r3     r3p 10.0.13.2
link r2     r2s 10.0.24.1 server ss2 10.0.24.2
link r3     r3s 10.0.34.1 server ss3 10.0.34.2

ip -n server addr add 10.0.100.10/32 dev lo

ip -n client route add default via 10.0.1.1
ip -n r1 route add 10.0.100.10 via 10.0.12.2 metric 100
ip -n r1 route add 10.0.100.10 via 10.0.13.2 metric 200
ip -n r2 route add 10.0.100.10 via 10.0.24.2
ip -n r2 route add 10.0.1.0/30 via 10.0.12.1
ip -n r3 route add 10.0.100.10 via 10.0.34.2
ip -n r3 route add 10.0.1.0/30 via 10.0.13.1
ip -n server route add 10.0.1.0/30 via 10.0.24.1 metric 100
ip -n server route add 10.0.1.0/30 via 10.0.34.1 metric 200
ip -n server route add 10.0.12.0/30 via 10.0.24.1

echo "Lab ready"
