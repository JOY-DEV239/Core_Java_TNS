# SmartClaim AI 🛡️

**Intelligent Healthcare Insurance Fraud Detection Platform**

SmartClaim AI is an advanced prototype designed to analyze healthcare insurance claim data using machine learning, anomaly detection, and behavioral pattern analysis. The system detects hidden fraud patterns, provides explainable AI insights, and visualizes risks in real-time through an interactive dashboard.

## Features

*   **Realistic Data Simulation:** Generates thousands of realistic healthcare claims with injected fraud patterns.
*   **Multi-Model Fraud Detection:** Employs a hybrid AI approach using Random Forest, XGBoost, and Isolation Forest.
*   **Explainable AI (XAI):** Uses feature importance to explain exactly *why* a claim was flagged.
*   **Real-Time Dashboard:** Built with Streamlit and Plotly for interactive data visualization, including risk distribution, hospital heatmaps, and network graphs.
*   **Fraud Alert System:** Highlights high-risk claims with customizable risk thresholds and clear suspicion reasons.

## Project Structure

```text
SmartClaim_AI/
│
├── data/                       # Contains generated simulation data
│   ├── healthcare_claims.csv   # The main generated dataset (5000+ records)
│   └── dashboard_sample.csv    # A sample dataset optimized for dashboard loading
│
├── models/                     # Saved trained machine learning models
│   ├── rf_model.pkl            # Random Forest model
│   ├── xgb_model.pkl           # XGBoost model
│   ├── iso_model.pkl           # Isolation Forest model
│   └── scaler.pkl              # StandardScaler for feature normalization
│
├── src/                        # Source code for data & models
│   ├── data_simulator.py       # Script to generate claims data
│   └── model_trainer.py        # Script to train and save ML models
│
├── app.py                      # Main Streamlit Dashboard application
├── requirements.txt            # Python dependencies
└── README.md                   # Project documentation
```

## Setup Instructions

### 1. Install Dependencies
Ensure you have Python installed. Use the provided `requirements.txt` to install the necessary packages.

```bash
pip install -r requirements.txt
```

### 2. Generate Data
Run the data simulator to generate the underlying dataset. This will create the `data/healthcare_claims.csv` file.

```bash
python src/data_simulator.py
```

### 3. Train Models
Run the model trainer to train the AI models. This will generate the `data/dashboard_sample.csv` file, and save `.pkl` files in the `models/` directory.

```bash
python src/model_trainer.py
```

### 4. Run the Dashboard
Start the real-time Streamlit dashboard. It will open in your default web browser.

```bash
streamlit run app.py
```

## Built With

*   **Python**
*   **Streamlit** (Frontend Dashboard)
*   **Scikit-Learn & XGBoost** (Machine Learning Pipeline)
*   **Plotly** (Interactive Data Visualizations)
*   **Pandas & NumPy** (Data Processing)
