import joblib
import streamlit as st
import pandas as pd
import plotly.express as px
import os

from streamlit_autorefresh import st_autorefresh


# ==========================================
# RCA DIAGNOSTIC FUNCTION
# ==========================================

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

    if dns_status != "Success":
        diagnoses.append("DNS Failure")
        evidence.append(f"DNS status: {dns_status}")

    elif pd.notna(dns_response) and dns_response > 200:
        diagnoses.append("Slow DNS Resolution")
        evidence.append(f"DNS response: {dns_response:.2f} ms")

    if pd.notna(gateway_loss) and gateway_loss >= 1:
        diagnoses.append("Gateway Packet Loss")
        evidence.append(f"Gateway packet loss: {gateway_loss:.2f}%")

    if pd.notna(gateway_latency) and gateway_latency > 50:
        diagnoses.append("High Gateway Latency")
        evidence.append(f"Gateway latency: {gateway_latency:.2f} ms")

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

    if pd.notna(gateway_jitter) and gateway_jitter > 20:
        diagnoses.append("High Gateway Jitter")
        evidence.append(f"Gateway jitter: {gateway_jitter:.2f} ms")

    if pd.notna(external_jitter) and external_jitter > 30:
        diagnoses.append("High External Jitter")
        evidence.append(f"External jitter: {external_jitter:.2f} ms")

    if not diagnoses:
        diagnoses.append("Healthy")

    return diagnoses, evidence


# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Network RCA Dashboard",
    page_icon="🌐",
    layout="wide"
)

# AUTOMATIC REFRESH EVERY 30 SECONDS
st_autorefresh(
    interval=30 * 1000,
    limit=None,
    key="network_dashboard_refresh"
)

st.title("🌐 AI-Powered Network Monitoring & RCA")
st.caption("Network performance monitoring and diagnostics")


# --------------------------------
# LOAD DATA
# --------------------------------

gateway_file = "data/raw/real_network_data.csv"
external_file = "data/raw/external_connectivity_data.csv"

if not os.path.exists(gateway_file):
    st.error("Gateway data file not found.")
    st.stop()

if not os.path.exists(external_file):
    st.error("External connectivity data file not found.")
    st.stop()


gateway_df = pd.read_csv(gateway_file)
external_df = pd.read_csv(external_file)

if external_df.empty:
    st.error("External connectivity data is empty.")
    st.stop()

# Convert timestamps
gateway_df["timestamp"] = pd.to_datetime(
    gateway_df["timestamp"], errors="coerce"
)

external_df["timestamp"] = pd.to_datetime(
    external_df["timestamp"], errors="coerce"
)

# Remove rows without valid timestamps
gateway_df = gateway_df.dropna(subset=["timestamp"])
external_df = external_df.dropna(subset=["timestamp"])

# Sort measurements chronologically
gateway_df = gateway_df.sort_values("timestamp").reset_index(drop=True)
external_df = external_df.sort_values("timestamp").reset_index(drop=True)

# Convert measurement columns to numeric
numeric_columns = [
    "gateway_latency_ms",
    "gateway_packet_loss_pct",
    "gateway_jitter_ms",
    "external_latency_ms",
    "external_packet_loss_pct",
    "external_jitter_ms",
    "dns_response_ms"
]

for column in numeric_columns:
    if column in external_df.columns:
        external_df[column] = pd.to_numeric(
            external_df[column], errors="coerce"
        )

# Define one consistent recent measurement window
recent_df = external_df.tail(20).copy()

if recent_df.empty:
    st.error("No valid network measurements available.")
    st.stop()






# ==========================================
# MACHINE LEARNING ROOT CAUSE PREDICTION
# ==========================================

st.header("🤖 Machine Learning Network Diagnosis")

try:
    # Load the live-data model
    live_model = joblib.load(
        "models/live_network_rca_model.pkl"
    )

    # Get latest live measurement
    latest = external_df.iloc[-1]

    # Prepare model input
    ml_input = pd.DataFrame([{
        "gateway_latency_ms": latest["gateway_latency_ms"],
        "gateway_packet_loss_pct": latest["gateway_packet_loss_pct"],
        "gateway_jitter_ms": latest["gateway_jitter_ms"],
        "external_latency_ms": latest["external_latency_ms"],
        "external_packet_loss_pct": latest["external_packet_loss_pct"],
        "external_jitter_ms": latest["external_jitter_ms"],
        "dns_response_ms": latest["dns_response_ms"]
    }])

    # Ensure values are numeric
    ml_input = ml_input.apply(
        pd.to_numeric, errors="coerce"
    )

    # Validate feature names and order
    expected_features = list(live_model.feature_names_in_)

    if list(ml_input.columns) != expected_features:
        raise ValueError(
            "ML input features do not match model features."
        )

    # Validate missing values
    if ml_input.isnull().any().any():
        raise ValueError(
            "Missing or invalid values detected. ML prediction skipped."
        )

    # Generate prediction
    prediction = live_model.predict(ml_input)[0]

    # Get model scores
    scores = live_model.predict_proba(ml_input)[0]

    # Display prediction
    if prediction == "Healthy":
        st.success(
            f"Predicted Network Condition: {prediction}"
        )
    else:
        st.warning(
            f"Predicted Network Condition: {prediction}"
        )

    # Display predicted class score
    predicted_index = list(
        live_model.classes_
    ).index(prediction)

    model_score = scores[predicted_index]

    st.metric(
        "Predicted Class Model Score",
        f"{model_score * 100:.2f}%"
    )

    st.caption(
        "Experimental Random Forest prediction. "
        "Model scores are not calibrated probabilities "
        "or confirmed root causes."
    )

        # Display all class scores
    score_df_ml = pd.DataFrame({
        "Fault Category": live_model.classes_,
        "Model Score": scores
    }).sort_values(
        "Model Score",
        ascending=False
    ).reset_index(drop=True)

    st.subheader("Fault Category Scores")

    st.dataframe(
        score_df_ml.style.format({
            "Model Score": "{:.2%}"
        }),
        use_container_width=True
    )

except Exception as e:
    st.error(
        f"ML diagnosis could not be generated: {e}"
    )




# ==========================================
# YOUR EXISTING DASHBOARD CODE CONTINUES
# ==========================================

# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.header("Dashboard Controls")

st.sidebar.write("Data Sources:")
st.sidebar.write("• Local Gateway")
st.sidebar.write("• External Connectivity")
st.sidebar.write("• DNS Resolution")

if st.sidebar.button("Refresh Dashboard"):
    st.rerun()


# --------------------------------
# MANUAL INTERNET SPEED TEST
# --------------------------------

import speedtest

st.header("Internet Speed Test")

st.write(
    "Click the button below to measure your current "
    "internet download speed, upload speed and ping."
)

if st.button("Run Speed Test", type="primary"):

    try:
        with st.spinner("Testing internet speed... Please wait."):

            st_instance = speedtest.Speedtest()
            st_instance.get_best_server()

            download_speed = (
                st_instance.download() / 1_000_000
            )

            upload_speed = (
                st_instance.upload() / 1_000_000
            )

            ping = st_instance.results.ping

            speed_results = {
                "Download": round(download_speed, 2),
                "Upload": round(upload_speed, 2),
                "Ping": round(ping, 2)
            }

            st.session_state["speed_results"] = speed_results

        st.success("Speed test completed successfully!")

    except Exception as e:
        st.error(f"Speed test failed: {e}")

# Display the last completed test results
if "speed_results" in st.session_state:

    results = st.session_state["speed_results"]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Download Speed",
        f"{results['Download']} Mbps"
    )

    col2.metric(
        "Upload Speed",
        f"{results['Upload']} Mbps"
    )

    col3.metric(
        "Ping",
        f"{results['Ping']} ms"
    )




# --------------------------------
# NETWORK KPI SECTION
# --------------------------------

st.header("Network Health Overview")

# Use the same latest 20 measurements
avg_gateway = recent_df["gateway_latency_ms"].mean()
avg_external = recent_df["external_latency_ms"].mean()

gateway_loss = recent_df["gateway_packet_loss_pct"].mean()
external_loss = recent_df["external_packet_loss_pct"].mean()

dns_success = (
    recent_df["dns_status"] == "Success"
).mean() * 100

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Gateway Latency",
    f"{avg_gateway:.2f} ms"
)

col2.metric(
    "External Latency",
    f"{avg_external:.2f} ms"
)

col3.metric(
    "Gateway Packet Loss",
    f"{gateway_loss:.1f}%"
)

col4.metric(
    "External Packet Loss",
    f"{external_loss:.1f}%"
)

col5.metric(
    "DNS Success Rate",
    f"{dns_success:.1f}%"
)

st.caption(
    f"KPIs calculated using the latest {len(recent_df)} measurements."
)


# --------------------------------
# DYNAMIC NETWORK HEALTH SCORE
# --------------------------------



def calculate_score(value, good, bad):
    if pd.isna(value):
        return 0.0

    if value <= good:
        return 100.0

    if value >= bad:
        return 0.0

    return ((bad - value) / (bad - good)) * 100


# Calculate average metrics from recent measurements
metrics = {
    "Gateway Latency": (
        recent_df["gateway_latency_ms"].mean(), 10, 50
    ),
    "External Latency": (
        recent_df["external_latency_ms"].mean(), 20, 100
    ),
    "Gateway Packet Loss": (
        recent_df["gateway_packet_loss_pct"].mean(), 0, 5
    ),
    "External Packet Loss": (
        recent_df["external_packet_loss_pct"].mean(), 0, 5
    ),
    "Gateway Jitter": (
        recent_df["gateway_jitter_ms"].mean(), 5, 20
    ),
    "External Jitter": (
        recent_df["external_jitter_ms"].mean(), 10, 30
    ),
    "DNS Response": (
        recent_df["dns_response_ms"].mean(), 50, 200
    )
}

# Calculate individual metric scores
score_data = []

for metric, values in metrics.items():
    value, good, bad = values

    score = calculate_score(value, good, bad)

    score_data.append({
        "Metric": metric,
        "Average Value": value,
        "Score": score
    })

score_df = pd.DataFrame(score_data)

# Treat DNS failures as a DNS health issue
dns_failures = (
    recent_df["dns_status"] != "Success"
).sum()

if dns_failures > 0:
    score_df.loc[
        score_df["Metric"] == "DNS Response", "Score"
    ] = 0

# Calculate overall score
health_score = score_df["Score"].mean()

if health_score >= 85:
    network_status = "Healthy"
elif health_score >= 65:
    network_status = "Warning"
else:
    network_status = "Critical"

# Display health score
st.subheader("Live Network Health Score")

col1, col2 = st.columns(2)

col1.metric(
    "Network Health Score",
    f"{health_score:.1f}/100"
)

col2.metric(
    "Network Status",
    network_status
)

st.progress(
    min(max(health_score / 100, 0), 1)
)

st.caption(
    f"Calculated using the latest {len(recent_df)} measurements. "
    "This is an experimental portfolio scoring model."
)

# Display individual scores
st.subheader("Live Health Score by Metric")

fig = px.bar(
    score_df,
    x="Score",
    y="Metric",
    orientation="h",
    text="Score",
    range_x=[0, 100],
    title="Network Health Scorecard"
)

fig.update_traces(
    texttemplate="%{text:.1f}",
    textposition="outside"
)

fig.update_layout(
    height=400,
    xaxis_title="Health Score",
    yaxis_title="",
    showlegend=False
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------
# PHASE 19: LIVE ANOMALY DETECTION
# --------------------------------

st.header("Live Network Anomaly Detection")

# Use the same latest 20 measurements
anomaly_df = recent_df.copy()

anomalies = []


# Check gateway latency
if (anomaly_df["gateway_latency_ms"] > 50).any():
    anomalies.append(
        "High gateway latency detected. Check Wi-Fi and router."
    )

# Check external latency
if (anomaly_df["external_latency_ms"] > 100).any():
    anomalies.append(
        "High external latency detected. Investigate ISP connectivity."
    )

# Check packet loss
if (
    (anomaly_df["gateway_packet_loss_pct"] >= 1).any()
):
    anomalies.append(
        "Gateway packet loss detected. Check local network conditions."
    )

if (
    (anomaly_df["external_packet_loss_pct"] >= 1).any()
):
    anomalies.append(
        "External packet loss detected. Investigate upstream connectivity."
    )

# Check jitter
if (anomaly_df["gateway_jitter_ms"] > 20).any():
    anomalies.append(
        "High gateway jitter detected."
    )

if (anomaly_df["external_jitter_ms"] > 30).any():
    anomalies.append(
        "High external jitter detected."
    )

# Check DNS
if (anomaly_df["dns_response_ms"] > 200).any():
    anomalies.append(
        "Slow DNS resolution detected."
    )

if (anomaly_df["dns_status"] != "Success").any():
    anomalies.append(
        "DNS resolution failure detected."
    )

# Display anomaly results
if anomalies:
    st.error("Network anomalies detected!")

    for anomaly in anomalies:
        st.warning(anomaly)

else:
    st.success(
        "No threshold-based anomalies detected "
        "in the latest 20 measurements."
    )

st.caption(
    "Experimental threshold-based detection. "
    "Thresholds are configurable and may need adjustment "
    "for your network."
)


# --------------------------------
# PHASE 21: COMPARATIVE ROOT CAUSE ANALYSIS
# --------------------------------

st.header("Comparative Root Cause Analysis")

# Get the latest network measurement
latest = external_df.iloc[-1]

# Extract latest measurements
gateway_latency = latest["gateway_latency_ms"]
external_latency = latest["external_latency_ms"]

gateway_loss = latest["gateway_packet_loss_pct"]
external_loss = latest["external_packet_loss_pct"]

gateway_jitter = latest["gateway_jitter_ms"]
external_jitter = latest["external_jitter_ms"]

dns_response = latest["dns_response_ms"]
dns_status = latest["dns_status"]

diagnoses = []
evidence = []

# 1. DNS investigation
if dns_status != "Success":
    diagnoses.append(
        "DNS Failure: DNS resolution was unsuccessful."
    )
    evidence.append("DNS status: Failed")

elif pd.notna(dns_response) and dns_response > 200:
    diagnoses.append(
        "Possible DNS performance issue: Resolution is slow."
    )
    evidence.append(
        f"DNS response time: {dns_response:.2f} ms"
    )

# 2. Gateway / local network investigation
if pd.notna(gateway_loss) and gateway_loss >= 1:
    diagnoses.append(
        "Possible local network issue: Gateway packet loss detected."
    )
    evidence.append(
        f"Gateway packet loss: {gateway_loss:.2f}%"
    )

if pd.notna(gateway_latency) and gateway_latency > 50:
    diagnoses.append(
        "Possible local network delay: Gateway latency is elevated."
    )
    evidence.append(
        f"Gateway latency: {gateway_latency:.2f} ms"
    )

# 3. External connectivity investigation
if pd.notna(external_loss) and external_loss >= 1:
    diagnoses.append(
        "Possible upstream connectivity issue: External packet loss detected."
    )
    evidence.append(
        f"External packet loss: {external_loss:.2f}%"
    )

if (
    pd.notna(gateway_latency)
    and pd.notna(external_latency)
    and gateway_latency <= 50
    and external_latency > 100
    and external_latency > gateway_latency * 3
):
    diagnoses.append(
        "Possible upstream or destination delay: "
        "External latency is elevated while gateway latency is relatively low."
    )

    evidence.append(
        f"External latency: {external_latency:.2f} ms"
    )

# 4. Jitter investigation
if pd.notna(gateway_jitter) and gateway_jitter > 20:
    diagnoses.append(
        "High gateway jitter: Investigate local network stability."
    )
    evidence.append(
        f"Gateway jitter: {gateway_jitter:.2f} ms"
    )

if pd.notna(external_jitter) and external_jitter > 30:
    diagnoses.append(
        "High external jitter: Investigate upstream network stability."
    )
    evidence.append(
        f"External jitter: {external_jitter:.2f} ms"
    )

# 5. Display diagnosis
if diagnoses:
    st.warning("Potential network issues identified.")

    for diagnosis in diagnoses:
        st.write("•", diagnosis)

    st.subheader("Supporting Evidence")

    for item in evidence:
        st.write("•", item)

else:
    st.success(
        "No configured RCA thresholds were crossed "
        "in the latest measurement."
    )

st.caption(
    "Comparative RCA uses experimental thresholds and the latest "
    "measurement. Findings indicate possible investigation areas, "
    "not confirmed root causes."
)



# ==========================================
# PHASE 23: INTERACTIVE RCA SCENARIO TESTING
# ==========================================

st.header("🧪 Interactive RCA Scenario Testing")

st.caption(
    "Select a simulated network condition to test "
    "the RCA diagnostic engine. Live network data is not modified."
)

scenario_tests = {
    "Healthy Network": {
        "inputs": {
            "dns_status": "Success",
            "dns_response": 5,
            "gateway_loss": 0,
            "gateway_latency": 5,
            "external_loss": 0,
            "external_latency": 15,
            "gateway_jitter": 2,
            "external_jitter": 3
        },
        "expected": ["Healthy"]
    },

    "DNS Failure": {
        "inputs": {
            "dns_status": "Failed",
            "dns_response": None,
            "gateway_loss": 0,
            "gateway_latency": 5,
            "external_loss": 0,
            "external_latency": 15,
            "gateway_jitter": 2,
            "external_jitter": 3
        },
        "expected": ["DNS Failure"]
    },

    "Gateway Packet Loss": {
        "inputs": {
            "dns_status": "Success",
            "dns_response": 5,
            "gateway_loss": 10,
            "gateway_latency": 5,
            "external_loss": 0,
            "external_latency": 15,
            "gateway_jitter": 2,
            "external_jitter": 3
        },
        "expected": ["Gateway Packet Loss"]
    },

    "High Gateway Latency": {
        "inputs": {
            "dns_status": "Success",
            "dns_response": 5,
            "gateway_loss": 0,
            "gateway_latency": 80,
            "external_loss": 0,
            "external_latency": 90,
            "gateway_jitter": 2,
            "external_jitter": 3
        },
        "expected": ["High Gateway Latency"]
    },

    "Upstream Latency": {
        "inputs": {
            "dns_status": "Success",
            "dns_response": 5,
            "gateway_loss": 0,
            "gateway_latency": 5,
            "external_loss": 0,
            "external_latency": 150,
            "gateway_jitter": 2,
            "external_jitter": 3
        },
        "expected": ["Possible Upstream Latency"]
    },

    "High Jitter": {
        "inputs": {
            "dns_status": "Success",
            "dns_response": 5,
            "gateway_loss": 0,
            "gateway_latency": 5,
            "external_loss": 0,
            "external_latency": 15,
            "gateway_jitter": 25,
            "external_jitter": 35
        },
        "expected": [
            "High Gateway Jitter",
            "High External Jitter"
        ]
    }
}

selected_scenario = st.selectbox(
    "Select a network scenario",
    list(scenario_tests.keys())
)

if st.button("Run RCA Scenario Test"):

    test_case = scenario_tests[selected_scenario]

    test_diagnoses, test_evidence = diagnose_network(
        **test_case["inputs"]
    )

    expected = test_case["expected"]

    st.subheader("Simulated Network Measurements")

    st.json(test_case["inputs"])

    st.subheader("RCA Diagnosis")

    for diagnosis in test_diagnoses:
        st.write("•", diagnosis)

    st.subheader("Supporting Evidence")

    if test_evidence:
        for item in test_evidence:
            st.write("•", item)
    else:
        st.write("No fault evidence detected.")

    # Compare actual and expected results
    if set(test_diagnoses) == set(expected):
        st.success(
            "PASS: RCA diagnosis matches the expected result."
        )
    else:
        st.error(
            "FAIL: RCA diagnosis does not match the expected result."
        )

        st.write("Expected:", expected)
        st.write("Actual:", test_diagnoses)



# --------------------------------
# LATENCY CHART
# --------------------------------

st.header("Network Latency Analysis")

fig_latency = px.line(
    external_df,
    x="timestamp",
    y=["gateway_latency_ms", "external_latency_ms"],
    markers=True,
    title="Gateway vs External Latency"
)

st.plotly_chart(
    fig_latency,
    use_container_width=True
)

# --------------------------------
# PACKET LOSS CHART
# --------------------------------

st.header("Packet Loss Analysis")

fig_loss = px.line(
    external_df,
    x="timestamp",
    y=[
        "gateway_packet_loss_pct",
        "external_packet_loss_pct"
    ],
    markers=True,
    title="Gateway vs External Packet Loss"
)

st.plotly_chart(
    fig_loss,
    use_container_width=True
)

# --------------------------------
# DNS PERFORMANCE
# --------------------------------

st.header("DNS Performance")

fig_dns = px.bar(
    external_df,
    x="timestamp",
    y="dns_response_ms",
    title="DNS Resolution Time"
)

st.plotly_chart(
    fig_dns,
    use_container_width=True
)



# --------------------------------
# NETWORK HEALTH & DIAGNOSTICS
# --------------------------------

st.header("Network Health & Root Cause Analysis")

# Use the latest 20 measurements
gateway_latency_avg = recent_df["gateway_latency_ms"].mean()
external_latency_avg = recent_df["external_latency_ms"].mean()

gateway_loss_avg = recent_df["gateway_packet_loss_pct"].mean()
external_loss_avg = recent_df["external_packet_loss_pct"].mean()

dns_failures = (
    recent_df["dns_status"] != "Success"
).sum()

# Determine preliminary health status
if gateway_loss_avg > 5 or external_loss_avg > 5:
    health_status = "Critical"
    st.error("Critical: Significant packet loss detected.")

elif gateway_latency_avg > 50 or external_latency_avg > 100:
    health_status = "Warning"
    st.warning("Warning: Elevated network latency detected.")

elif dns_failures > 0:
    health_status = "Warning"
    st.warning("Warning: DNS resolution failures detected.")

else:
    health_status = "Healthy"
    st.success("Network appears healthy based on available measurements.")

st.subheader("Diagnostic Findings")

findings = []

if gateway_loss_avg >= 1:
    findings.append(
        "Gateway packet loss detected. Investigate local Wi-Fi and router."
    )

if external_loss_avg >= 1:
    findings.append(
        "External packet loss detected. Investigate upstream connectivity."
    )

if gateway_latency_avg > 50:
    findings.append(
        "Elevated gateway latency. Check local network conditions."
    )

if external_latency_avg > 100 and gateway_latency_avg <= 50:
    findings.append(
        "Elevated external latency. Investigate ISP routing or destination."
    )

if dns_failures > 0:
    findings.append(
        "DNS failures detected. Check DNS resolver configuration."
    )

if not findings:
    findings.append(
        "No abnormalities detected by the current diagnostic rules."
    )

for finding in findings:
    st.write("•", finding)

st.info(
    f"Overall network assessment: {health_status}"
)

st.caption(
    "Preliminary rule-based assessment. Thresholds are configurable "
    "and do not establish a definitive root cause."
)


# --------------------------------
# RAW DATA
# --------------------------------

with st.expander("View Gateway Measurements"):
    st.dataframe(
        gateway_df,
        use_container_width=True
    )

with st.expander("View External Measurements"):
    st.dataframe(
        external_df,
        use_container_width=True
    )

st.caption(
    "AI Network RCA Project | Portfolio Version 1.0"
)
