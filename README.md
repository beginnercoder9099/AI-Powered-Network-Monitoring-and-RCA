# AI-Powered Network Monitoring and Root Cause Analysis

An independent Python-based portfolio project combining network monitoring, machine learning, anomaly detection, and root cause analysis (RCA) in an interactive Streamlit dashboard.

The project explores how network performance measurements can be used to identify connectivity problems, classify network conditions, and support root cause investigation.

---

## Project Overview

Network performance issues can arise from DNS resolution problems, gateway latency, packet loss, jitter, and upstream connectivity degradation.

This project brings together network measurement collection, data processing, machine learning, explainability, and rule-based diagnosis to investigate these conditions.

It includes a dashboard for viewing network measurements, model predictions, diagnostic findings, and historical performance information.

## Key Features

- Network measurement collection
- Gateway and external connectivity monitoring
- DNS response-time monitoring
- Machine learning-based network classification
- Rule-based root cause analysis
- SHAP-based model explainability
- Network health score and KPI visualizations
- Controlled network scenario testing
- Historical performance charts
- Interactive Streamlit dashboard

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Machine learning | Scikit-learn |
| Explainable AI | SHAP |
| Dashboard | Streamlit |
| Visualization | Plotly, Matplotlib, Seaborn |
| Model persistence | Joblib / Pickle |
| Development | Jupyter Notebook |

## Project Architecture

```text
Network Measurements
        |
        v
Network Data Collection
        |
        v
Data Processing and Feature Engineering
        |
        v
Machine Learning Model
        |
        +-------------------+
        |                   |
        v                   v
ML Classification     Rule-Based RCA
        |                   |
        +---------+---------+
                  |
                  v
          Diagnostic Results
                  |
                  v
          Streamlit Dashboard
                  |
                  v
       Visualizations and Insights
```

## Network Scenarios Tested

The project includes six controlled network scenarios.

### 1. Healthy Network

![Healthy Network](reports/screenshots/01_Healthy_Network.png)

### 2. DNS Failure

![DNS Failure](reports/screenshots/02_DNS_Failure.png)

### 3. Gateway Packet Loss

![Gateway Packet Loss](reports/screenshots/03_Gateway_Packet_Loss.png)

### 4. High Gateway Latency

![High Gateway Latency](reports/screenshots/04_High_Gateway_Latency.png)

### 5. Upstream Latency

![Upstream Latency](reports/screenshots/05_Upstream_Latency.png)

### 6. High Jitter

![High Jitter](reports/screenshots/06_High_Jitter.png)

These are controlled test scenarios and should not be interpreted as evidence of production network incidents.

## Machine Learning

The project explores machine learning models for classifying network conditions.

The six classification categories are:

- Healthy
- DNS Failure
- Network Congestion
- Gateway Failure
- High Latency
- Packet Loss

### Development Results

The Random Forest model achieved approximately **91.75% accuracy** during development on the synthetic labelled dataset.

Important evaluation notes:

- The labelled training dataset was synthetically generated.
- The test set was consulted repeatedly during development.
- The reported accuracy is a development result, not an untouched independent benchmark.
- Real collected network measurements were not independently labelled for model validation.
- Model scores are not calibrated probabilities.

SHAP was also used to investigate feature contributions to model predictions.

## Repository Structure

```text
AI-Powered-Network-Monitoring-and-RCA/
|
├── app.py
├── network_collector.py
├── rca_scenario_test.py
├── requirements.txt
├── README.md
|
├── notebooks/
|   ├── 01_Data_Generation.ipynb
|   ├── 03_Data_Cleaning_EDA.ipynb
|   ├── 04_Feature_Engineering.ipynb
|   ├── 05_Machine_Learning.ipynb
|   ├── 06_Realistic_Data_Generation.ipynb
|   ├── 07_Machine_Learning_V2.ipynb
|   ├── 08_Rule-Based_Network_RCA.ipynb
|   ├── 09_Model_Explainability_SHAP.ipynb
|   └── 10_AI_Root_Cause_Recommendation_Engine.ipynb
|
├── models/
|   ├── README.md
|   └── live_network_rca_model.pkl
|
└── reports/
    ├── screenshots/
    ├── network_diagnostic_report.csv
    ├── network_health_report.csv
    ├── rca_model_comparison.csv
    ├── rule_based_rca_summary.csv
    └── weighted_rca_error_analysis.csv
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/beginnercoder9099/AI-Powered-Network-Monitoring-and-RCA.git
```

### 2. Open the project directory

```bash
cd AI-Powered-Network-Monitoring-and-RCA
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit dashboard

```bash
streamlit run app.py
```

Open the local URL displayed by Streamlit in your browser.

## Reports and Analysis

The `reports/` directory contains:

- Network diagnostic report
- Network health report
- Model comparison results
- Rule-based RCA summary
- Weighted RCA error analysis

## Limitations

- This is an independent portfolio prototype, not a production enterprise deployment.
- Synthetic labelled data and real collected network measurements are separate datasets.
- Model evaluation results are development results and require independent validation.
- Diagnostic thresholds and the network health score are project-specific.
- Pickle model files require compatible Python and library versions and should only be loaded from trusted sources.

## Future Improvements

- Cross-platform server-level connectivity monitoring
- Improved gateway discovery
- Better timestamp synchronization
- Robust missing-data handling
- Independent real-world model validation
- Model score calibration
- Expanded automated testing
- Improved root cause evidence and recommendations

## Author

**Independent Data Science and Network Monitoring Portfolio Project**

GitHub: [beginnercoder9099](https://github.com/beginnercoder9099)
