# Processador de Telemetria de Voo
import time, threading
from collections import defaultdict
from scapy.all import IP
throughput_data = defaultdict(lambda: {"bytes_total": 0, "packets": 0})
data_lock = threading.Lock()
def get_current_window(window_size=1): return int(time.time() // window_size * window_size)
def add_packet_data(packet, server_ip=None):
    if not packet.haslayer(IP): return
    window = get_current_window()
    with data_lock:
        throughput_data[window]["packets"] += 1
        throughput_data[window]["bytes_total"] += len(packet)
def get_and_clear_old_data():
    current_window = get_current_window(); previous_window = current_window - 1
    with data_lock:
        data_to_send = throughput_data.get(previous_window, {})
        keys_to_delete = [k for k in throughput_data if k < current_window - 300]
        for key in keys_to_delete: del throughput_data[key]
        return {str(previous_window): data_to_send} if data_to_send else None
