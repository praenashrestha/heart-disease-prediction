# app/utils/preprocessing.py
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib
import warnings
warnings.filterwarnings('ignore')

class HeartDiseasePreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = [
            'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 
            'restecg', 'thalach', 'exang', 'oldpeak', 
            'slope', 'ca', 'thal'
        ]
        
    def load_data(self, filepath):
        """Load and clean UCI Heart Disease dataset"""
        columns = self.feature_names + ['target']
        
        try:
            data = pd.read_csv(filepath)
            if len(data.columns) != len(columns):
                data = pd.read_csv(filepath, names=columns, header=None)
        except:
            data = pd.read_csv(filepath, names=columns, header=None)
        
        # Clean data
        data = data.replace('?', np.nan)
        data = data.dropna()
        
        for col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce')
            
        data = data.dropna()
        data['target'] = (data['target'] > 0).astype(int)
        
        return data
    
    def feature_engineering(self, data):
        """Create additional features"""
        data = data.copy()
        
        # Avoid division by zero
        data['bp_age_ratio'] = data['trestbps'] / np.maximum(data['age'], 1)
        
        # Heart rate reserve
        max_hr = 220 - data['age']
        data['hr_reserve'] = max_hr - data['thalach']
        
        return data
    
    def preprocess(self, data, is_training=True):
        """Complete preprocessing pipeline"""
        try:
            # Feature engineering
            data = self.feature_engineering(data)
            
            # Start with original features only
            X = data[self.feature_names].copy()
            y = data['target'].copy() if 'target' in data.columns else None
            
            # Add engineered features
            X = X.copy()
            X['bp_age_ratio'] = data['bp_age_ratio']
            X['hr_reserve'] = data['hr_reserve']
            
            # Ensure all features are numeric
            for col in X.columns:
                X[col] = pd.to_numeric(X[col], errors='coerce')
            
            # Fill any NaN values that might have been created
            X = X.fillna(X.median())
            
            # Scale features
            if is_training:
                X_scaled = pd.DataFrame(
                    self.scaler.fit_transform(X),
                    columns=X.columns,
                    index=X.index
                )
            else:
                X_scaled = pd.DataFrame(
                    self.scaler.transform(X),
                    columns=X.columns,
                    index=X.index
                )
                
            return X_scaled, y
            
        except Exception as e:
            print(f"Preprocessing error: {e}")
            raise
    
    def save_preprocessor(self, filepath):
        """Save preprocessing objects"""
        try:
            joblib.dump({
                'scaler': self.scaler,
                'label_encoders': self.label_encoders,
                'feature_names': self.feature_names
            }, filepath)
            print(f"Preprocessor saved to {filepath}")
        except Exception as e:
            print(f"Error saving preprocessor: {e}")
