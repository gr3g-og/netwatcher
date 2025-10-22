#!/usr/bin/env python3
"""
netwatcher.py
Simple periodic scanner: discovers hosts in a subnet via TCP connect probes,
checks a few ports, and logs first_seen/last_seen into devices.csv.

Warning: Run this on networks you are allowed to scan. Run as normal user (no raw sockets used),
but scanning many IPs/ports may require increased timeouts/limits.

Usage:
    python3 netwatcher.py
"""

import ipaddress
import socket
import threading
import csv
import time
from datetime import datetime
from queue import Queue

# CONFIG: change to your local subnet
SUBNET = "192.168.1.0/24"         # change to your subnet
PORTS_TO_CHECK = [22, 80, 443, 445]  # common ports to test
THREADS = 100
TIMEOUT = 0.4                    # socket timeout in seconds
SCAN_INTERVAL = 300              # seconds between full scans (5 minutes)
CSV_FILE = "devices.csv"

# Helper functions
def now_iso():
    return datetime.utcnow().isoformat() + "Z"

def scan_ip_ports(ip, ports):
    """Return list of ports that accepted a TCP connect (fast check)."""
    open_ports = []
    for p in ports:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(TIMEOUT)
        try:
            s.connect((str(ip), p))
            open_ports.append(p)
        except Exception:
            pass
        finally:
            s.close()
    return open_ports

# Threaded worker to pop IPs from queue and scan
def worker(q, results):
    while True:
        ip = q.get()
        if ip is None:
            break
        try:
            open_ports = scan_ip_ports(ip, PORTS_TO_CHECK)
            if open_ports:
                results.append((str(ip), open_ports))
        except Exception:
            pass
        q.task_done()

# CSV read/write helpers
def load_devices():
    devices = {}
    try:
        with open(CSV_FILE, newline='') as f:
            reader = csv.DictReader(f)
            for r in reader:
                devices[r['ip']] = {
                    'mac': r.get('mac',''),
                    'first_seen': r.get('first_seen',''),
                    'last_seen': r.get('last_seen',''),
                    'ports': set(int(x) for x in r.get('ports','').split() if x)
                }
    except FileNotFoundError:
        pass
    return devices

def save_devices(devices):
    fieldnames = ['ip','mac','first_seen','last_seen','ports']
    with open(CSV_FILE, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for ip, info in devices.items():
            writer.writerow({
                'ip': ip,
                'mac': info.get('mac',''),
                'first_seen': info.get('first_seen',''),
                'last_seen': info.get('last_seen',''),
                'ports': " ".join(str(x) for x in sorted(info.get('ports',[])))
            })

def main_loop():
    devices = load_devices()
    net = ipaddress.ip_network(SUBNET, strict=False)
    ips = [str(ip) for ip in net.hosts()]
    print(f"[{now_iso()}] Starting netwatcher on {SUBNET} ({len(ips)} hosts). Scanning every {SCAN_INTERVAL}s")

    while True:
        start = time.time()
        q = Queue()
        results = []
        # start worker threads
        threads = []
        for _ in range(THREADS):
            t = threading.Thread(target=worker, args=(q, results), daemon=True)
            t.start()
            threads.append(t)
        # enqueue IPs
        for ip in ips:
            q.put(ip)
        # wait for finish
        q.join()
        # stop workers
        for _ in range(THREADS):
            q.put(None)
        for t in threads:
            t.join(timeout=0.1)

        detected_ips = set()
        for ip, open_ports in results:
            detected_ips.add(ip)
            entry = devices.get(ip)
            if entry is None:
                devices[ip] = {
                    'mac': '',
                    'first_seen': now_iso(),
                    'last_seen': now_iso(),
                    'ports': set(open_ports)
                }
                print(f"[{now_iso()}] NEW {ip} open_ports={open_ports}")
            else:
                # update ports and last_seen
                entry['last_seen'] = now_iso()
                entry['ports'].update(open_ports)
                print(f"[{now_iso()}] SEEN {ip} open_ports={open_ports}")

        # Optionally mark offline hosts (not detected in this run) by leaving them alone
        # or you could add an 'offline_since' field if not seen for N scans.

        save_devices(devices)
        duration = time.time() - start
        print(f"[{now_iso()}] Scan done in {duration:.1f}s. {len(detected_ips)} hosts detected. CSV updated.")
        # sleep until next scan
        time.sleep(SCAN_INTERVAL)

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
