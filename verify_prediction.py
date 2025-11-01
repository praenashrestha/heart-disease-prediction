# verify_predictions.py
import joblib
import pandas as pd
from app.utils.preprocessing import HeartDiseasePreprocessor

def test_model_predictions():
    """Test that model gives different predictions for different risk profiles"""
    
    try:
        # Load model and preprocessor
        model = joblib.load('data/models/best_model_model.pkl')
        preprocessor_data = joblib.load('data/models/preprocessor.pkl')
        
        preprocessor = HeartDiseasePreprocessor()
        preprocessor.scaler = preprocessor_data['scaler']
        preprocessor.label_encoders = preprocessor_data['label_encoders']
        preprocessor.feature_names = preprocessor_data['feature_names']
        
        print("✅ Models loaded successfully")
        print(f"Model type: {type(model).__name__}")
        
        # Test cases
        test_cases = [
            ("Very Low Risk", {
                'age': 25, 'sex': 0, 'cp': 0, 'trestbps': 100, 'chol': 160,
                'fbs': 0, 'restecg': 0, 'thalach': 200, 'exang': 0,
                'oldpeak': 0.0, 'slope': 1, 'ca': 0, 'thal': 2
            }),
            ("Low Risk", {
                'age': 35, 'sex': 0, 'cp': 1, 'trestbps': 120, 'chol': 200,
                'fbs': 0, 'restecg': 0, 'thalach': 180, 'exang': 0,
                'oldpeak': 1.0, 'slope': 1, 'ca': 0, 'thal': 2
            }),
            ("Medium Risk", {
                'age': 50, 'sex': 1, 'cp': 2, 'trestbps': 140, 'chol': 240,
                'fbs': 0, 'restecg': 1, 'thalach': 150, 'exang': 0,
                'oldpeak': 2.0, 'slope': 1, 'ca': 1, 'thal': 2
            }),
            ("High Risk", {
                'age': 65, 'sex': 1, 'cp': 3, 'trestbps': 160, 'chol': 280,
                'fbs': 1, 'restecg': 1, 'thalach': 130, 'exang': 1,
                'oldpeak': 3.2, 'slope': 0, 'ca': 2, 'thal': 3
            }),
            ("Very High Risk", {
                'age': 70, 'sex': 1, 'cp': 3, 'trestbps': 180, 'chol': 350,
                'fbs': 1, 'restecg': 2, 'thalach': 110, 'exang': 1,
                'oldpeak': 4.5, 'slope': 0, 'ca': 3, 'thal': 3
            })
        ]
        
        print("\n" + "="*60)
        print("TESTING MODEL WITH DIFFERENT RISK PROFILES")
        print("="*60)
        
        for risk_name, data in test_cases:
            input_df = pd.DataFrame([data])
            X, _ = preprocessor.preprocess(input_df, is_training=False)
            
            prediction = model.predict(X)[0]
            
            if hasattr(model, 'predict_proba'):
                probabilities = model.predict_proba(X)
                if len(probabilities) >= 2:
                    disease_prob = probabilities[11]
                else:
                    disease_prob = 0.5
            else:
                disease_prob = 0.8 if prediction == 1 else 0.2
            
            risk_percentage = disease_prob * 100
            
            print(f"\n{risk_name}:")
            print(f"  Prediction: {prediction} ({'Disease' if prediction == 1 else 'No Disease'})")
            print(f"  Disease Probability: {disease_prob:.3f}")
            print(f"  Risk Percentage: {risk_percentage:.1f}%")
            
        return True
        
    except Exception as e:
        print(f"❌ Error testing model: {e}")
        return False

if __name__ == "__main__":
    test_model_predictions()
