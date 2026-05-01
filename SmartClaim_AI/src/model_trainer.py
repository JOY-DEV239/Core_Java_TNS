import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from xgboost import XGBClassifier
import joblib
import os

def load_and_preprocess_data(data_path='data/healthcare_claims.csv'):
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)
    
    # Setup categorical encoding
    categorical_cols = ['Treatment_Type', 'Claim_Approval_Status', 'Patient_ID', 'Hospital_ID', 'Doctor_ID']
    label_encoders = {}
    
    for col in categorical_cols:
        le = LabelEncoder()
        df[col + '_encoded'] = le.fit_transform(df[col])
        label_encoders[col] = le
    
    # Features for training
    features = [
        'Claim_Amount', 'Number_of_Procedures', 'Patient_Age', 
        'Previous_Claims_Count', 'Average_Claim_Value', 'Hospital_Risk_Score',
        'Treatment_Type_encoded', 'Claim_Approval_Status_encoded',
        'Patient_Claim_Frequency', 'Treatment_Anomaly_Score', 'Claims_Per_Hosp_Month'
    ]
    
    X = df[features]
    y = df['Fraud_Label']
    
    # Feature scaling
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=features)
    
    print("Data preprocessing complete.")
    return X_scaled_df, y, df, scaler

def train_models():
    os.makedirs('models', exist_ok=True)
    
    X, y, original_df, scaler = load_and_preprocess_data()
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, class_weight='balanced')
    rf_model.fit(X_train, y_train)
    rf_acc = rf_model.score(X_test, y_test)
    print(f"Random Forest Accuracy: {rf_acc:.4f}")
    
    print("Training XGBoost...")
    xgb_model = XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42, scale_pos_weight=5)
    xgb_model.fit(X_train, y_train)
    xgb_acc = xgb_model.score(X_test, y_test)
    print(f"XGBoost Accuracy: {xgb_acc:.4f}")
    
    print("Training Isolation Forest (Anomaly Detection)...")
    # IF doesn't use labels for training, it's unsupervised
    iso_model = IsolationForest(contamination=0.1, random_state=42)
    iso_model.fit(X) # fit on all data for anomaly scoring
    
    # Save models
    print("Saving models...")
    joblib.dump(rf_model, 'models/rf_model.pkl')
    joblib.dump(xgb_model, 'models/xgb_model.pkl')
    joblib.dump(iso_model, 'models/iso_model.pkl')
    joblib.dump(scaler, 'models/scaler.pkl')
    
    # Save a small sample for the dashboard
    sample_data = original_df.sample(n=500, random_state=42)
    sample_data.to_csv('data/dashboard_sample.csv', index=False)
    print("Saved sample data for dashboard.")
    print("✅ Training pipeline finished.")

if __name__ == "__main__":
    train_models()
