from scapy.all import sniff
from detector import extract_features, update_flow, detect_attack
import threading, os, time
from datetime import datetime

blocked_ips = set()

stats = {
    "total": 0,
    "attacks": 0,
    "normal": 0,
    "logs": [],
    "latest": {
        "result": "Normal Traffic",
        "attack_type": "Normal",
        "ip": "-"
    }
}

def block_ip(ip):
    if ip in blocked_ips:
        return

    os.system(f'netsh advfirewall firewall add rule name="Block_{ip}" dir=in action=block remoteip={ip}')
    blocked_ips.add(ip)
    print("🚫 Blocked:", ip)

def process_packet(packet):

    print("🔥 PACKET RECEIVED")   # DEBUG

    features = extract_features(packet)
    if not features:
        return

    ip = features["ip"]

    # ONLY ignore localhost
    if ip.startswith("127."):
        return

    flow = update_flow(features)
    attack = detect_attack(flow)

    stats["total"] += 1

    if attack != "Normal":
        stats["attacks"] += 1

        block_ip(ip)

        stats["latest"] = {
            "result": "Intrusion Detected",
            "attack_type": attack,
            "ip": ip
        }

        print("🚨 ATTACK:", attack, ip)

        log = f"{datetime.now()} | {attack} | {ip}"

    else:
        stats["normal"] += 1

        stats["latest"] = {
            "result": "Normal Traffic",
            "attack_type": "Normal",
            "ip": ip
        }

        log = f"{datetime.now()} | Normal | {ip}"

    stats["logs"].append(log)

    with open("logs/detection_logs.txt", "a") as f:
        f.write(log + "\n")

def start_sniffing():
    print("🚀 IDS Started...")

    # 🔥 CRITICAL FIX: REMOVE iface
    sniff(prn=process_packet, store=0)

def run_sniffer():
    t = threading.Thread(target=start_sniffing)
    t.daemon = True
    t.start()