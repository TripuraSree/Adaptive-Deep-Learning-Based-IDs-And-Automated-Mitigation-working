import time
import numpy as np
import joblib
from collections import defaultdict

model = joblib.load("models/model.pkl")
scaler = joblib.load("models/scaler.pkl")

FLOW_TIMEOUT = 8

flows = defaultdict(lambda: {
    "count": 0,
    "bytes": 0,
    "start": time.time(),
    "last": time.time(),
    "ports": set(),
    "syn": 0
})

# ---------------- FEATURE EXTRACTION ----------------
def extract_features(packet):
    from scapy.layers.inet import IP, TCP

    if IP not in packet:
        return None

    ip = packet[IP].src
    size = len(packet)
    now = time.time()

    port = 0
    syn = 0

    if TCP in packet:
        port = packet[TCP].dport
        try:
            flags = int(packet[TCP].flags)
            if flags & 0x02:
                syn = 1
        except:
            pass

    return {
        "ip": ip,
        "size": size,
        "time": now,
        "port": port,
        "syn": syn
    }

# ---------------- FLOW UPDATE ----------------
def update_flow(f):
    ip = f["ip"]
    now = f["time"]

    flow = flows[ip]

    if now - flow["start"] > FLOW_TIMEOUT:
        flows[ip] = {
            "count": 0,
            "bytes": 0,
            "start": now,
            "last": now,
            "ports": set(),
            "syn": 0
        }
        flow = flows[ip]

    flow["count"] += 1
    flow["bytes"] += f["size"]
    flow["last"] = now
    flow["ports"].add(f["port"])
    flow["syn"] += f["syn"]

    return flow

# ---------------- 🔥 REPLACE THIS FUNCTION ----------------
def detect_attack(flow):

    duration = flow["last"] - flow["start"] + 1

    pps = flow["count"] / duration
    bps = flow["bytes"] / duration
    ports = len(flow["ports"])
    syn = flow["syn"]

    print(f"PPS={pps:.2f}, BPS={bps:.2f}, PORTS={ports}, SYN={syn}")

    # 🔥 FORCE DEMO DETECTION

    if pps > 4:
        return "DoS Attack"

    if syn > 3:
        return "SYN Flood"

    if ports > 2:
        return "Port Scan"

    if bps > 800:
        return "Data Flood"

    if flow["count"] > 20:
        return "Brute Force"

    return "Normal"