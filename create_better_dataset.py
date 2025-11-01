# create_better_dataset.py
import pandas as pd
import numpy as np
import os

def create_diverse_heart_dataset():
    """Create a more diverse heart disease dataset"""
    np.random.seed(42)
    n_samples = 500  # Increase sample size
    
    # Create more realistic data with clear patterns
    data = []
    
    # Generate samples with different risk profiles
    for i in range(n_samples):
        # Randomly choose risk level for this sample
        risk_type = np.random.choice(['low', 'medium', 'high'], p=[0.4, 0.35, 0.25])
        
        if risk_type == 'low':
            # Low risk profile - younger, healthier
            age = np.random.normal(35, 8, 1)[0]
            age = max(25, min(50, age))
            sex = np.random.choice([0, 1], p=[0.6, 0.4])  # More females in low risk
            cp = np.random.choice([0, 1, 2, 3], p=[0.7, 0.2, 0.08, 0.02])
            trestbps = np.random.normal(115, 10, 1)
            trestbps = max(90, min(140, trestbps))
            chol = np.random.normal(190, 25, 1)
            chol = max(150, min(240, chol))
            fbs = np.random.choice([0, 1], p=[0.9, 0.1])
            restecg = np.random.choice([0, 1, 2], p=[0.8, 0.18, 0.02])
            thalach = np.random.normal(175, 15, 1)
            thalach = max(140, min(200, thalach))
            exang = np.random.choice([0, 1], p=[0.85, 0.15])
            oldpeak = np.random.exponential(0.5, 1)
            oldpeak = min(2.0, oldpeak)
            slope = np.random.choice([0, 1, 2], p=[0.1, 0.6, 0.3])
            ca = np.random.choice([0, 1, 2, 3], p=[0.8, 0.15, 0.04, 0.01])
            thal = np.random.choice([1, 2, 3], p=[0.1, 0.8, 0.1])
            target = np.random.choice([0, 1], p=[0.85, 0.15])  # 15% chance of disease
            
        elif risk_type == 'medium':
            # Medium risk profile
            age = np.random.normal(50, 8, 1)
            age = max(40, min(65, age))
            sex = np.random.choice([0, 1], p=[0.45, 0.55])
            cp = np.random.choice([0, 1, 2, 3], p=[0.4, 0.3, 0.2, 0.1])
            trestbps = np.random.normal(135, 15, 1)
            trestbps = max(110, min(170, trestbps))
            chol = np.random.normal(230, 30, 1)
            chol = max(180, min(300, chol))
            fbs = np.random.choice([0, 1], p=[0.8, 0.2])
            restecg = np.random.choice([0, 1, 2], p=[0.6, 0.35, 0.05])
            thalach = np.random.normal(150, 20, 1)
            thalach = max(110, min(180, thalach))
            exang = np.random.choice([0, 1], p=[0.65, 0.35])
            oldpeak = np.random.exponential(1.2, 1)
            oldpeak = min(4.0, oldpeak)
            slope = np.random.choice([0, 1, 2], p=[0.2, 0.5, 0.3])
            ca = np.random.choice([0, 1, 2, 3], p=[0.6, 0.25, 0.12, 0.03])
            thal = np.random.choice([1, 2, 3], p=[0.15, 0.6, 0.25])
            target = np.random.choice([0, 1], p=[0.5, 0.5])  # 50% chance
            
        else:  # high risk
            # High risk profile - older, more risk factors
            age = np.random.normal(62, 8, 1)
            age = max(50, min(80, age))
            sex = np.random.choice([0, 1], p=[0.25, 0.75])  # More males in high risk
            cp = np.random.choice([0, 1, 2, 3], p=[0.15, 0.25, 0.35, 0.25])
            trestbps = np.random.normal(155, 20, 1)
            trestbps = max(130, min(200, trestbps))
            chol = np.random.normal(270, 40, 1)
            chol = max(220, min(400, chol))
            fbs = np.random.choice([0, 1], p=[0.6, 0.4])
            restecg = np.random.choice([0, 1, 2], p=[0.3, 0.6, 0.1])
            thalach = np.random.normal(130, 20, 1)
            thalach = max(80, min(160, thalach))
            exang = np.random.choice([0, 1], p=[0.4, 0.6])
            oldpeak = np.random.exponential(2.0, 1)
            oldpeak = min(6.0, oldpeak)
            slope = np.random.choice([0, 1, 2], p=[0.5, 0.3, 0.2])
            ca = np.random.choice([0, 1, 2, 3], p=[0.3, 0.35, 0.25, 0.1])
            thal = np.random.choice([1, 2, 3], p=[0.05, 0.35, 0.6])
            target = np.random.choice([0, 1], p=[0.2, 0.8])  # 80% chance of disease
        
        # Round values appropriately
        sample = {
            'age': int(age),
            'sex': int(sex),
            'cp': int(cp),
            'trestbps': int(trestbps),
            'chol': int(chol),
            'fbs': int(fbs),
            'restecg': int(restecg),
            'thalach': int(thalach),
            'exang': int(exang),
            'oldpeak': round(oldpeak, 1),
            'slope': int(slope),
            'ca': int(ca),
            'thal': int(thal),
            'target': int(target)
        }
        
        data.append(sample)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Save dataset
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/heart.csv', index=False)
    
    print(f"✅ Enhanced dataset created!")
    print(f"Shape: {df.shape}")
    print(f"Target distribution:\n{df['target'].value_counts()}")
    print(f"Target distribution (%):\n{df['target'].value_counts(normalize=True)*100}")
    
    # Show sample stats by risk level
    print(f"\nAge distribution by target:")
    print(df.groupby('target')['age'].describe())
    
    return df

if __name__ == "__main__":
    create_diverse_heart_dataset()
