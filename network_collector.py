
import subprocess
import re
import time
import socket
import statistics
import pandas as pd
import os
from datetime import datetime

# Network configuration
GATEWAY = "192.168.1.1"
EXTERNAL_TARGET = "8.8.8.8"

OUTPUT_FILE = "data/raw/external_connectivity_data.csv"

os.makedirs("data/raw", exist_ok=True)



def ping_test(host):

    command = ["ping", "-n", "4", "-w", "1000", host]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=8
        )

        output = result.stdout

        # Extract packet-loss percentage
        loss_match = re.search(
            r"\((\d+)%\s*loss\)",
            output,
            re.IGNORECASE
        )

        # Do not assume 100% loss if parsing fails
        if not loss_match:
            print(f"Could not parse packet-loss result for {host}")
            print(output)
            return None, None, None

        loss = float(loss_match.group(1))

        # Extract individual latency values
        latency_matches = re.findall(
            r"time([=<])\s*(\d+)\s*ms",
            output,
            re.IGNORECASE
        )

        latencies = []

        for symbol, value in latency_matches:
            latency = float(value)

            if symbol == "<":
                latency = 0.5

            latencies.append(latency)

        if latencies:
            avg_latency = statistics.mean(latencies)

            jitter = (
                statistics.pstdev(latencies)
                if len(latencies) > 1 else 0.0
            )
        else:
            avg_latency = None
            jitter = None

        return avg_latency, loss, jitter

    except subprocess.TimeoutExpired:
        print(f"Ping command timed out for {host}")
        return None, None, None

    except Exception as e:
        print("Ping error:", e)
        return None, None, None



def dns_test():

    start = time.perf_counter()

    try:
        socket.gethostbyname("google.com")

        response_time = (
            time.perf_counter() - start
        ) * 1000

        return response_time, "Success"

    except socket.gaierror:
        return None, "Failed"


def collect_network_data():

    gateway_latency, gateway_loss, gateway_jitter = (
        ping_test(GATEWAY)
    )

    external_latency, external_loss, external_jitter = (
        ping_test(EXTERNAL_TARGET)
    )

    dns_response, dns_status = dns_test()

    record = {
        "timestamp": datetime.now(),
        "gateway_latency_ms": gateway_latency,
        "gateway_packet_loss_pct": gateway_loss,
        "gateway_jitter_ms": gateway_jitter,
        "external_latency_ms": external_latency,
        "external_packet_loss_pct": external_loss,
        "external_jitter_ms": external_jitter,
        "dns_response_ms": dns_response,
        "dns_status": dns_status
    }

    new_data = pd.DataFrame([record])

    new_data.to_csv(
        OUTPUT_FILE,
        mode="a",
        header=not os.path.exists(OUTPUT_FILE)
              or os.path.getsize(OUTPUT_FILE) == 0,
        index=False
    )

    print("\nNetwork measurement saved:")
    print(new_data.to_string(index=False))


print("AUTOMATED NETWORK MONITORING STARTED")
print("Collection interval: 30 seconds")
print("Press CTRL + C to stop.\n")

try:
    while True:

        collect_network_data()

        time.sleep(30)

except KeyboardInterrupt:
    print("\nNetwork monitoring stopped.")
