
import pandas as pd


def diagnose_network(
    dns_status,
    dns_response,
    gateway_loss,
    gateway_latency,
    external_loss,
    external_latency,
    gateway_jitter,
    external_jitter
):
    diagnoses = []
    evidence = []

    # 1. DNS investigation
    if dns_status != "Success":
        diagnoses.append("DNS Failure")
        evidence.append(f"DNS status: {dns_status}")

    elif pd.notna(dns_response) and dns_response > 200:
        diagnoses.append("Slow DNS Resolution")
        evidence.append(f"DNS response: {dns_response:.2f} ms")

    # 2. Gateway investigation
    if pd.notna(gateway_loss) and gateway_loss >= 1:
        diagnoses.append("Gateway Packet Loss")
        evidence.append(f"Gateway packet loss: {gateway_loss:.2f}%")

    if pd.notna(gateway_latency) and gateway_latency > 50:
        diagnoses.append("High Gateway Latency")
        evidence.append(f"Gateway latency: {gateway_latency:.2f} ms")

    # 3. External connectivity investigation
    if pd.notna(external_loss) and external_loss >= 1:
        diagnoses.append("External Packet Loss")
        evidence.append(f"External packet loss: {external_loss:.2f}%")

    if (
        pd.notna(gateway_latency)
        and pd.notna(external_latency)
        and gateway_latency <= 50
        and external_latency > 100
        and external_latency > gateway_latency * 3
    ):
        diagnoses.append("Possible Upstream Latency")
        evidence.append(f"External latency: {external_latency:.2f} ms")

    # 4. Jitter investigation
    if pd.notna(gateway_jitter) and gateway_jitter > 20:
        diagnoses.append("High Gateway Jitter")
        evidence.append(f"Gateway jitter: {gateway_jitter:.2f} ms")

    if pd.notna(external_jitter) and external_jitter > 30:
        diagnoses.append("High External Jitter")
        evidence.append(f"External jitter: {external_jitter:.2f} ms")

    if not diagnoses:
        diagnoses.append("Healthy")

    return diagnoses, evidence


# --------------------------------
# TEST SCENARIOS
# --------------------------------

scenarios = {
    "Healthy Network": {
        "dns_status": "Success",
        "dns_response": 5,
        "gateway_loss": 0,
        "gateway_latency": 5,
        "external_loss": 0,
        "external_latency": 15,
        "gateway_jitter": 2,
        "external_jitter": 3
    },

    "DNS Failure": {
        "dns_status": "Failed",
        "dns_response": None,
        "gateway_loss": 0,
        "gateway_latency": 5,
        "external_loss": 0,
        "external_latency": 15,
        "gateway_jitter": 2,
        "external_jitter": 3
    },

    "Gateway Packet Loss": {
        "dns_status": "Success",
        "dns_response": 5,
        "gateway_loss": 10,
        "gateway_latency": 5,
        "external_loss": 0,
        "external_latency": 15,
        "gateway_jitter": 2,
        "external_jitter": 3
    },

    "High Gateway Latency": {
        "dns_status": "Success",
        "dns_response": 5,
        "gateway_loss": 0,
        "gateway_latency": 80,
        "external_loss": 0,
        "external_latency": 90,
        "gateway_jitter": 2,
        "external_jitter": 3
    },

    "Upstream Latency": {
        "dns_status": "Success",
        "dns_response": 5,
        "gateway_loss": 0,
        "gateway_latency": 5,
        "external_loss": 0,
        "external_latency": 150,
        "gateway_jitter": 2,
        "external_jitter": 3
    },

    "High Jitter": {
        "dns_status": "Success",
        "dns_response": 5,
        "gateway_loss": 0,
        "gateway_latency": 5,
        "external_loss": 0,
        "external_latency": 15,
        "gateway_jitter": 25,
        "external_jitter": 35
    }
}


# --------------------------------
# RUN TESTS
# --------------------------------

print("\n========== RCA SCENARIO TEST RESULTS ==========\n")

for scenario_name, measurements in scenarios.items():

    diagnoses, evidence = diagnose_network(**measurements)

    print("SCENARIO:", scenario_name)
    print("DIAGNOSIS:", ", ".join(diagnoses))

    if evidence:
        print("EVIDENCE:")
        for item in evidence:
            print("-", item)

    print("-" * 50)

print("\nAll six scenarios executed.")
