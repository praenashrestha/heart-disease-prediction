# test_preprocessing.py
import pandas as pd
from app.utils.preprocessing import HeartDiseasePreprocessor

def test_preprocessing():
    """Test the preprocessing pipeline"""
    
    # Create sample data
    sample_data = pd.DataFrame({
        'age': [63, 37, 41, 56, 62],
        'sex': [1, 1, 0, 1, 0],
        'cp': [3, 2, 1, 1, 0],
        'trestbps': [145, 130, 130, 120, 140],
        'chol': [233, 250, 204, 236, 268],
        'fbs': [1, 0, 0, 0, 0],
        'restecg': [0, 1, 0, 1, 0],
        'thalach': [150, 187, 172, 178, 160],
        'exang': [0, 0, 0, 0, 0],
        'oldpeak': [2.3, 3.5, 1.4, 0.8, 3.6],
        'slope': [0, 1, 2, 2, 0],
        'ca': [0, 0, 0, 0, 2],
        'thal': [1, 2, 2, 2, 2],
        'target': [1, 0, 1, 0, 1]
    })
    
    # Test preprocessing
    preprocessor = HeartDiseasePreprocessor()
    
    try:
        X, y = preprocessor.preprocess(sample_data, is_training=True)
        
        print("✅ Preprocessing successful!")
        print(f"Input shape: {sample_data.shape}")
        print(f"Output X shape: {X.shape}")
        print(f"Output y shape: {y.shape}")
        print(f"Features: {list(X.columns)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Preprocessing failed: {e}")
        return False

if __name__ == "__main__":
    test_preprocessing()
