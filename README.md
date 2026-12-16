# AI-Powered Network Monitoring and Root Cause Analysis

An independent Python-based portfolio project for monitoring network performance, identifying connectivity problems, and exploring possible root causes using machine learning and rule-based analysis.

## Project Overview

This project combines network measurement collection, data analysis, machine learning, anomaly detection, and root cause analysis in an interactive Streamlit dashboard.

## Key Features

- Network measurement collection
- Gateway and external connectivity measurements
- DNS response monitoring
- Machine learning-based network classification
- Rule-based root cause analysis
- SHAP-based model explainability
- Network health score and KPI visualizations
- Controlled scenario testing
- Interactive Streamlit dashboard

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- Streamlit
- Plotly
- SHAP
- Matplotlib

## Project Structure

```text
AI_Network_RCA/
├── app.py
├── network_collector.py
├── rca_scenario_test.py
├── notebooks/
├── models/
├── reports/
└── README.md
```

## Machine Learning

The project uses synthetic labelled network data for model development and evaluation. The reported development accuracy is approximately 91.75%.

These results are not a measure of production performance or validation on independently labelled real-world network data.

## Running the Dashboard

Install the required Python dependencies and run the Streamlit application:

```bash
streamlit run app.py
```

## Important Limitations

- This is an independent portfolio prototype, not a production enterprise deployment.
- Real collected network measurements and synthetic labelled training data are separate.
- Model scores should not be interpreted as calibrated probabilities.
- Diagnostic thresholds are project-specific and are not universal network SLAs.

## Future Improvements

- Cross-platform server-level connectivity monitoring
- Improved data validation and timestamp synchronization
- Independent model evaluation
- More robust root cause recommendations
- Automated testing and deployment documentation

## Author

Independent Data Science and Network Monitoring Portfolio Project.
