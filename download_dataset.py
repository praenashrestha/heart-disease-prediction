# download_dataset.py
import pandas as pd
import requests
import os

def download_uci_heart_dataset():
    """Download UCI Heart Disease dataset"""
    
    # Create directory
    os.makedirs('data/raw', exist_ok=True)
    
    # Method 1: Try direct download from UCI repository
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data"
    
    try:
        print("Downloading UCI Heart Disease dataset...")
        response = requests.get(url)
        
        if response.status_code == 200:
            # Save the raw data
            with open('data/raw/processed.cleveland.data', 'wb') as f:
                f.write(response.content)
            
            # Convert to CSV with proper headers
            column_names = [
                'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 
                'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal', 'target'
            ]
            
            # Read the data and handle missing values
            df = pd.read_csv('data/raw/processed.cleveland.data', 
                           names=column_names, 
                           header=None,
                           na_values=['?'])
            
            # Clean the data
            df = df.dropna()  # Remove rows with missing values
            
            # Convert target to binary (0: no disease, 1-4: disease present)
            df['target'] = (df['target'] > 0).astype(int)
            
            # Save as CSV
            df.to_csv('data/raw/heart.csv', index=False)
            
            print(f"✅ Dataset downloaded successfully!")
            print(f"Shape: {df.shape}")
            print(f"Target distribution:\n{df['target'].value_counts()}")
            
            return True
            
    except Exception as e:
        print(f"Direct download failed: {e}")
        return False

def download_from_ucimlrepo():
    """Alternative: Use ucimlrepo package"""
    try:
        print("Installing ucimlrepo...")
        os.system("pip install ucimlrepo")
        
        from ucimlrepo import fetch_ucirepo
        
        # Fetch dataset
        heart_disease = fetch_ucirepo(id=45)
        
        # Data (as pandas dataframes)
        X = heart_disease.data.features
        y = heart_disease.data.targets
        
        # Combine features and target
        df = pd.concat([X, y], axis=1)
        df.columns = [
            'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg', 
            'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal', 'target'
        ]
        
        # Convert target to binary
        df['target'] = (df['target'] > 0).astype(int)
        
        # Save dataset
        os.makedirs('data/raw', exist_ok=True)
        df.to_csv('data/raw/heart.csv', index=False)
        
        print(f"✅ Dataset downloaded using ucimlrepo!")
        print(f"Shape: {df.shape}")
        print(f"Target distribution:\n{df['target'].value_counts()}")
        
        return True
        
    except Exception as e:
        print(f"ucimlrepo download failed: {e}")
        return False

def create_sample_dataset():
    """Fallback: Create sample dataset for testing"""
    import numpy as np
    
    print("Creating sample dataset for testing...")
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Generate 300 sample records
    n_samples = 300
    
    data = {
        'age': np.random.randint(29, 78, n_samples),
        'sex': np.random.choice([0, 1], n_samples),
        'cp': np.random.choice([0, 1, 2, 3], n_samples),
        'trestbps': np.random.randint(90, 200, n_samples),
        'chol': np.random.randint(120, 400, n_samples),
        'fbs': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
        'restecg': np.random.choice([0, 1, 2], n_samples, p=[0.5, 0.4, 0.1]),
        'thalach': np.random.randint(70, 200, n_samples),
        'exang': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
        'oldpeak': np.random.uniform(0, 6, n_samples).round(1),
        'slope': np.random.choice([0, 1, 2], n_samples, p=[0.2, 0.5, 0.3]),
        'ca': np.random.choice([0, 1, 2, 3], n_samples, p=[0.6, 0.2, 0.15, 0.05]),
        'thal': np.random.choice([1, 2, 3], n_samples, p=[0.1, 0.7, 0.2]),
        'target': np.random.choice([0, 1], n_samples, p=[0.55, 0.45])
    }
    
    df = pd.DataFrame(data)
    
    # Save to CSV
    os.makedirs('data/raw', exist_ok=True)
    df.to_csv('data/raw/heart.csv', index=False)
    
    print(f"✅ Sample dataset created: data/raw/heart.csv")
    print(f"Shape: {df.shape}")
    print(f"Target distribution:\n{df['target'].value_counts()}")
    
    return True

def main():
    """Try multiple methods to get the dataset"""
    
    print("🏥 Downloading Heart Disease Dataset...")
    print("-" * 50)
    
    # Try method 1: Direct download
    if download_uci_heart_dataset():
        return
    
    print("\nTrying alternative method...")
    
    # Try method 2: ucimlrepo package
    if download_from_ucimlrepo():
        return
    
    print("\nCreating sample dataset for testing...")
    
    # Fallback: Create sample data
    create_sample_dataset()

if __name__ == "__main__":
    main()
