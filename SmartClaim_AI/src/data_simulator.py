import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_claims_data(num_records=6000, output_path='data/healthcare_claims.csv'):
    print("Starting generation of healthcare claims data...")
    np.random.seed(42)
    
    # 1. Base entities
    patient_ids = [f"P{str(i).zfill(5)}" for i in range(1, 2000)] # ~2000 unique patients
    hospital_ids = [f"H{str(i).zfill(3)}" for i in range(1, 51)]  # 50 hospitals
    doctor_ids = [f"D{str(i).zfill(4)}" for i in range(1, 201)]   # 200 doctors
    treatment_types = ['Consultation', 'Surgery', 'Physiotherapy', 'Lab Test', 'MRI/CT Scan', 'Emergency', 'ICU', 'Dental']
    approval_statuses = ['Approved', 'Rejected', 'Pending']
    
    # Inject fraud patterns: certain hospitals/doctors are more prone to fraud
    high_risk_hospitals = np.random.choice(hospital_ids, size=5, replace=False)
    high_risk_doctors = np.random.choice(doctor_ids, size=15, replace=False)
    
    start_date = datetime(2023, 1, 1)
    data = []
    
    for i in range(num_records):
        claim_id = f"C{str(i+1).zfill(6)}"
        patient = np.random.choice(patient_ids)
        hospital = np.random.choice(hospital_ids)
        doctor = np.random.choice(doctor_ids)
        
        # Weighted probabilities for treatments
        treatment = np.random.choice(treatment_types, p=[0.25, 0.1, 0.15, 0.2, 0.1, 0.1, 0.05, 0.05])
        
        age = int(np.random.normal(45, 15))
        age = max(1, min(age, 100))
        
        # Fraud logic
        is_fraud = 0
        fraud_prob = 0.05 # Baseline 5% fraud rate
        
        if hospital in high_risk_hospitals:
            fraud_prob += 0.20
        if doctor in high_risk_doctors:
            fraud_prob += 0.20
            
        if np.random.random() < fraud_prob:
            is_fraud = 1
            
        # Amounts logic
        base_amounts = {
            'Consultation': 150, 'Surgery': 5000, 'Physiotherapy': 300, 
            'Lab Test': 100, 'MRI/CT Scan': 800, 'Emergency': 1500, 
            'ICU': 8000, 'Dental': 400
        }
        
        base_amt = base_amounts[treatment]
        if is_fraud:
            # Anomalous logic: usually much higher amount
            claim_amount = np.random.normal(base_amt * 3, base_amt * 0.5)
            num_procedures = np.random.randint(3, 10)
        else:
            claim_amount = np.random.normal(base_amt, base_amt * 0.2)
            num_procedures = np.random.randint(1, 4)
            
        claim_amount = max(50, round(claim_amount, 2))
        
        # Date logic
        days_offset = np.random.randint(0, 500)
        claim_date = start_date + timedelta(days=days_offset)
        
        # Context logic
        prev_claims = np.random.randint(0, 5) if not is_fraud else np.random.randint(3, 12)
        avg_claim_val = np.random.normal(base_amt, 100) if not is_fraud else np.random.normal(base_amt * 1.5, 200)
        avg_claim_val = max(10, round(avg_claim_val, 2))
        
        # Hospital risk
        hosp_risk = np.random.uniform(0.1, 0.4) if hospital not in high_risk_hospitals else np.random.uniform(0.6, 0.95)
        
        # Approval
        approval = np.random.choice(approval_statuses, p=[0.7, 0.2, 0.1])
        if is_fraud and np.random.random() < 0.6:
            approval = 'Rejected'
            
        data.append({
            'Claim_ID': claim_id,
            'Patient_ID': patient,
            'Hospital_ID': hospital,
            'Doctor_ID': doctor,
            'Treatment_Type': treatment,
            'Claim_Amount': claim_amount,
            'Number_of_Procedures': num_procedures,
            'Claim_Date': claim_date.strftime('%Y-%m-%d'),
            'Patient_Age': age,
            'Previous_Claims_Count': prev_claims,
            'Average_Claim_Value': avg_claim_val,
            'Hospital_Risk_Score': round(hosp_risk, 2),
            'Claim_Approval_Status': approval,
            'Fraud_Label': is_fraud
        })
        
    df = pd.DataFrame(data)
    
    # ---- FEATURE ENGINEERING / PREPROCESSING ----
    print("Performing feature engineering...")
    df['Claim_Date'] = pd.to_datetime(df['Claim_Date'])
    
    # Feature: Claim frequency per patient
    patient_freq = df.groupby('Patient_ID').size().reset_index(name='Patient_Claim_Frequency')
    df = df.merge(patient_freq, on='Patient_ID', how='left')
    
    # Feature: Claim anomaly score compared to global avg for treatment
    treatment_avg = df.groupby('Treatment_Type')['Claim_Amount'].mean().reset_index(name='Global_Treatment_Avg')
    df = df.merge(treatment_avg, on='Treatment_Type', how='left')
    df['Treatment_Anomaly_Score'] = (df['Claim_Amount'] / df['Global_Treatment_Avg']).round(2)
    df.drop(columns=['Global_Treatment_Avg'], inplace=True)
    
    # Time-based feature: Claims per hospital per month (Spike detection proxy)
    df['Month_Year'] = df['Claim_Date'].dt.to_period('M')
    hosp_month_vol = df.groupby(['Hospital_ID', 'Month_Year']).size().reset_index(name='Claims_Per_Hosp_Month')
    df = df.merge(hosp_month_vol, on=['Hospital_ID', 'Month_Year'], how='left')
    df.drop(columns=['Month_Year'], inplace=True)
    
    # Save the dataset
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    print(f"✅ Generated {len(df)} records of simulated claims data at '{output_path}'.")
    print(f"📊 Fraud prevalence: {df['Fraud_Label'].mean()*100:.2f}%")
    
    return df

if __name__ == "__main__":
    # If run standalone, will generate the data in ../data/ relative to cwd if we run it from src/
    # But let's assume it's run from project root: python src/data_simulator.py
    generate_claims_data(output_path='data/healthcare_claims.csv')
