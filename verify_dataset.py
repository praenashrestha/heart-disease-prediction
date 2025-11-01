# verify_dataset.py
import pandas as pd

def verify_dataset():
    """Verify the downloaded dataset"""
    
    try:
        df = pd.read_csv('data/raw/heart.csv')
        
        print("✅ Dataset loaded successfully!")
        print(f"Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print(f"\nFirst few rows:")
        print(df.head())
        print(f"\nTarget distribution:")
        print(df['target'].value_counts())
        print(f"\nData types:")
        print(df.dtypes)
        
        # Check for missing values
        missing = df.isnull().sum()
        if missing.any():
            print(f"\nMissing values:")
            print(missing[missing > 0])
        else:
            print("\n✅ No missing values!")
            
        return True
        
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return False

if __name__ == "__main__":
    verify_dataset()
