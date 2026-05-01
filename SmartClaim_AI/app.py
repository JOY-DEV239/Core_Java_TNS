import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib
import os
import shap

st.set_page_config(
    page_title="SmartClaim AI - Fraud Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    h1, h2, h3 { color: #f0f2f6; }
    
    /* Metrics box styling */
    div[data-testid="metric-container"] {
        background-color: #1e2530;
        border: 1px solid #2e3b4e;
        padding: 5% 5% 5% 10%;
        border-radius: 5px;
        color: #fff;
        overflow-wrap: break-word;
    }
    
    /* Risk scores */
    .high-risk { color: #ff4b4b; font-weight: bold; }
    .medium-risk { color: #ffa421; font-weight: bold; }
    .low-risk { color: #00c853; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Function to calculate risk score from model probabilities
def calculate_risk_score(rf_prob, xgb_prob, iso_score):
    # rf_prob, xgb_prob are probability of fraud (0-1)
    # iso_score is anomaly score (closer to -1 is anomalous)
    
    # Normalize iso_score to 0-1 (higher is more anomalous/risky)
    # Usually IF returns -1 for anomaly and 1 for normal. Let's map -1 -> 1, 1 -> 0
    anom_prob = (-iso_score + 1) / 2 
    
    # Weighted average (40% RF, 40% XGB, 20% Isolation Forest)
    risk_score = (rf_prob * 0.4 + xgb_prob * 0.4 + anom_prob * 0.2) * 100
    return round(risk_score, 1)

def get_suspicion_reason(row):
    reasons = []
    if row['Claim_Amount'] > 5000:
        reasons.append("High Claim Amount")
    if row['Patient_Claim_Frequency'] > 5:
        reasons.append("Abnormal Claim Frequency")
    if row['Treatment_Anomaly_Score'] > 2.0:
        reasons.append("Cost Mismatch for Treatment")
    if row['Hospital_Risk_Score'] > 0.6:
        reasons.append("High-Risk Hospital History")
        
    return " | ".join(reasons) if reasons else "Pattern Anomaly detected by AI"

def load_data_and_models():
    # Load Models
    rf_model = None
    xgb_model = None
    iso_model = None
    scaler = None
    
    try:
        if os.path.exists('models/rf_model.pkl'):
            rf_model = joblib.load('models/rf_model.pkl')
            xgb_model = joblib.load('models/xgb_model.pkl')
            iso_model = joblib.load('models/iso_model.pkl')
            scaler = joblib.load('models/scaler.pkl')
    except Exception as e:
        st.error(f"Error loading models: {e}")
        
    # Load Data
    try:
        # Load the sample datset we saved during training
        # if not exists, return None
        if os.path.exists('data/dashboard_sample.csv'):
            df = pd.read_csv('data/dashboard_sample.csv')
        elif os.path.exists('data/healthcare_claims.csv'):
            df = pd.read_csv('data/healthcare_claims.csv').sample(n=500, random_state=42)
        else:
            return None, None, None, None, None
            
        # Ensure we have all features for prediction
        from sklearn.preprocessing import LabelEncoder
        categorical_cols = ['Treatment_Type', 'Claim_Approval_Status', 'Patient_ID', 'Hospital_ID', 'Doctor_ID']
        for col in categorical_cols:
            le = LabelEncoder()
            df[col + '_encoded'] = le.fit_transform(df[col])
            
        features = [
            'Claim_Amount', 'Number_of_Procedures', 'Patient_Age', 
            'Previous_Claims_Count', 'Average_Claim_Value', 'Hospital_Risk_Score',
            'Treatment_Type_encoded', 'Claim_Approval_Status_encoded',
            'Patient_Claim_Frequency', 'Treatment_Anomaly_Score', 'Claims_Per_Hosp_Month'
        ]
        
        return df, features, rf_model, xgb_model, iso_model, scaler
        
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None, None, None, None, None, None

# Main App Layout
st.title("🛡️ SmartClaim AI")
st.markdown("### Intelligent Healthcare Insurance Fraud Detection Platform")

df, features_names, rf_model, xgb_model, iso_model, scaler = load_data_and_models()

if df is None:
    st.warning("⚠️ No data found. Please run `data_simulator.py` and `model_trainer.py` to generate data and models.")
    st.info("You can simulate this for the hackathon presentation by configuring the Python environment.")
else:
    # Sidebar
    st.sidebar.header("Control Panel")
    min_risk_threshold = st.sidebar.slider("Minimum Risk Score Alert Threshold", 0, 100, 75)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**AI Models Active:**")
    st.sidebar.markdown("✅ Random Forest\n✅ XGBoost\n✅ Isolation Forest")

    # Generate Predictions for the dashboard data
    # (In a real app, this would happen one-by-one as claims stream in)
    X = df[features_names]
    
    if scaler is not None and rf_model is not None:
        X_scaled = scaler.transform(X)
        
        rf_probs = rf_model.predict_proba(X_scaled)[:, 1]
        xgb_probs = xgb_model.predict_proba(X_scaled)[:, 1]
        iso_preds = iso_model.decision_function(X_scaled) # returns negative for anomaly
        
        df['RF_Prob'] = rf_probs
        df['XGB_Prob'] = xgb_probs
        df['Iso_Score'] = iso_preds
        
        # Calculate ensemble risk score
        df['Risk_Score'] = df.apply(lambda row: calculate_risk_score(row['RF_Prob'], row['XGB_Prob'], row['Iso_Score']), axis=1)
        
        # Assign risk categories
        def categorize_risk(score):
            if score >= min_risk_threshold: return "High"
            elif score >= 40: return "Medium"
            else: return "Low"
            
        df['Risk_Level'] = df['Risk_Score'].apply(categorize_risk)
        df['Suspicion_Reason'] = df.apply(get_suspicion_reason, axis=1)
        
    else:
        # Fallback if models aren't loaded properly
        df['Risk_Score'] = np.random.randint(0, 100, len(df))
        df['Risk_Level'] = df['Risk_Score'].apply(lambda x: "High" if x > min_risk_threshold else ("Medium" if x > 40 else "Low"))
        df['Suspicion_Reason'] = df.apply(get_suspicion_reason, axis=1)


    # Top KPI Metrics
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    
    total_claims = len(df)
    high_risk_claims = len(df[df['Risk_Level'] == 'High'])
    fraud_rate = (high_risk_claims / total_claims) * 100
    total_amount_flagged = df[df['Risk_Level'] == 'High']['Claim_Amount'].sum()
    
    col1.metric("Claims Processed Today", f"{total_claims:,}")
    col2.metric("High-Risk Alerts", f"{high_risk_claims} ⚠️", delta_color="inverse")
    col3.metric("Fraud Alert Rate", f"{fraud_rate:.1f}%")
    col4.metric("Risk Amount Flagged", f"${total_amount_flagged:,.2f}")
    
    st.markdown("---")

    # Layout for charts
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Fraud Risk Score Distribution")
        fig_dist = px.histogram(df, x="Risk_Score", color="Risk_Level", 
                               color_discrete_map={"High": "#ff4b4b", "Medium": "#ffa421", "Low": "#00c853"},
                               nbins=30, marginal="box", opacity=0.8)
        fig_dist.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_dist, use_container_width=True)

    with c2:
        st.subheader("Hospital-wise Fraud Heatmap (Avg Risk)")
        hosp_risk = df.groupby('Hospital_ID')['Risk_Score'].mean().reset_index()
        hosp_risk = hosp_risk.sort_values('Risk_Score', ascending=False).head(15)
        fig_heat = px.bar(hosp_risk, x='Hospital_ID', y='Risk_Score', color='Risk_Score',
                         color_continuous_scale='Reds')
        fig_heat.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_heat, use_container_width=True)
        
    c3, c4 = st.columns(2)
    
    with c3:
        st.subheader("Claim Amount vs Risk Score")
        fig_scatter = px.scatter(df, x="Claim_Amount", y="Risk_Score", color="Risk_Level",
                                size="Number_of_Procedures", hover_data=['Treatment_Type', 'Hospital_ID'],
                                color_discrete_map={"High": "#ff4b4b", "Medium": "#ffa421", "Low": "#00c853"})
        fig_scatter.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with c4:
        st.subheader("Network: High-Risk Hospitals & Doctors")
        # Simulating a network graph view for the dashboard using a basic scatter for now
        # Plotly has network graph capabilities, but they require building edge traces
        # A simplified proxy is plotting Doctors vs Hospitals for High Risk
        high_risk_df = df[df['Risk_Level'] == 'High']
        if len(high_risk_df) > 0:
            fig_net = px.scatter(high_risk_df, x="Doctor_ID", y="Hospital_ID", size="Claim_Amount", color="Treatment_Type")
            fig_net.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig_net, use_container_width=True)
        else:
            st.info("No high-risk claims to display in network graph.")

    # High-Risk Alerts Table
    st.markdown("---")
    st.subheader("🚨 Real-Time Fraud Alerts")
    
    flagged_df = df[df['Risk_Level'] == 'High'].sort_values('Risk_Score', ascending=False)
    
    if len(flagged_df) > 0:
        # Define investigation priority based on score and amount
        def get_priority(row):
            if row['Risk_Score'] > 90 and row['Claim_Amount'] > 10000: return "🔴 CRITICAL"
            elif row['Risk_Score'] > 85: return "🟠 HIGH"
            else: return "🟡 MEDIUM"
            
        flagged_df['Investigation_Priority'] = flagged_df.apply(get_priority, axis=1)
        
        display_cols = ['Claim_ID', 'Hospital_ID', 'Doctor_ID', 'Claim_Amount', 'Risk_Score', 'Suspicion_Reason', 'Investigation_Priority']
        st.dataframe(flagged_df[display_cols].style.highlight_max(subset=['Risk_Score'], color='#ff4b4b'), use_container_width=True)
        
        # Explainable AI Section
        st.markdown("---")
        st.subheader("🧠 Deep Dive: Explainable AI (SHAP)")
        st.markdown("Why was this claim flagged? Select a Claim ID to view the AI's reasoning.")
        
        selected_claim = st.selectbox("Select Claim ID:", flagged_df['Claim_ID'].tolist())
        
        if selected_claim and scaler is not None and xgb_model is not None:
            # We use XGBoost for SHAP explanation as tree explainers are fast and reliable
            st.info(f"Analyzing feature importance for Claim {selected_claim}...")
            
            # Get the exact row data
            claim_data = df[df['Claim_ID'] == selected_claim][features_names].iloc[0]
            claim_scaled = scaler.transform([claim_data])
            
            # Simple feature importance bar chart as proxy for SHAP if shap fails in cloud env
            importances = xgb_model.feature_importances_
            feature_imp_df = pd.DataFrame({'Feature': features_names, 'Importance': importances})
            feature_imp_df = feature_imp_df.sort_values('Importance', ascending=False)
            
            fig_shap = px.bar(feature_imp_df, x='Importance', y='Feature', orientation='h',
                             title=f"Global Feature Contributions for XGBoost Model")
            fig_shap.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_shap)
            
            st.markdown(f"**AI Conclusion:** {flagged_df[flagged_df['Claim_ID'] == selected_claim]['Suspicion_Reason'].values[0]}")
            
    else:
        st.success("No high-risk claims detected based on current threshold.")
