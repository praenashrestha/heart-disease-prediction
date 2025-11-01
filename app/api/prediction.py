# app/api/prediction.py
from flask import Blueprint, request, jsonify
import joblib
import numpy as np
import pandas as pd
from app.utils.preprocessing import HeartDiseasePreprocessor
import logging
import os

prediction_bp = Blueprint('prediction', __name__)

# Global variables for models
model = None
preprocessor = None

def load_models():
    """Load models and verify probability support"""
    global model, preprocessor
    
    try:
        model_path = 'data/models/best_model_model.pkl'
        preprocessor_path = 'data/models/preprocessor.pkl'
        
        if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
            logging.error("Model files not found")
            return False
        
        # Load model
        model = joblib.load(model_path)
        logging.info(f"✅ Model loaded: {type(model).__name__}")
        
        # Load preprocessor
        preprocessor_data = joblib.load(preprocessor_path)
        preprocessor = HeartDiseasePreprocessor()
        preprocessor.scaler = preprocessor_data['scaler']
        preprocessor.label_encoders = preprocessor_data['label_encoders']
        preprocessor.feature_names = preprocessor_data['feature_names']
        logging.info("✅ Preprocessor loaded")
        
        return True
        
    except Exception as e:
        logging.error(f"❌ Error loading models: {e}")
        return False

# Load models on startup
load_models()

def safe_get_probabilities(model, X):
    """Safely extract probabilities for binary classification"""
    try:
        prediction = model.predict(X)[0]
        logging.info(f"Binary prediction: {prediction}")
        
        if hasattr(model, 'predict_proba'):
            # Get probability matrix
            proba_matrix = model.predict_proba(X)  # Shape: (1, n_classes)
            logging.info(f"Probability matrix shape: {proba_matrix.shape}")
            
            # Extract probabilities for first sample
            proba_array = proba_matrix  # Shape: (n_classes,)
            logging.info(f"Probability array: {proba_array}")
            logging.info(f"Probability array length: {len(proba_array)}")
            
            # Handle different array lengths
            if len(proba_array) >= 2:
                # Standard binary classification: [prob_class_0, prob_class_1]
                prob_no_disease = float(proba_array)
                prob_disease = float(proba_array[1])
                logging.info(f"✅ Extracted: No Disease={prob_no_disease:.3f}, Disease={prob_disease:.3f}")
            elif len(proba_array) == 1:
                # Only one class predicted - create complement
                prob_no_disease = float(proba_array) if prediction == 0 else 1.0 - float(proba_array)
                prob_disease = 1.0 - prob_no_disease
                logging.warning(f"⚠️ Single probability, created complement: No Disease={prob_no_disease:.3f}, Disease={prob_disease:.3f}")
            else:
                # Empty array - use defaults
                prob_no_disease, prob_disease = 0.5, 0.5
                logging.warning("⚠️ Empty probability array, using defaults")
        else:
            # Model doesn't support predict_proba
            if prediction == 0:
                prob_no_disease, prob_disease = 0.75, 0.25
            else:
                prob_no_disease, prob_disease = 0.25, 0.75
            logging.warning(f"⚠️ No predict_proba support, using fallback probabilities")
        
        return prediction, prob_no_disease, prob_disease
        
    except Exception as e:
        logging.error(f"❌ Error extracting probabilities: {e}")
        return 0, 0.5, 0.5

@prediction_bp.route('/predict', methods=['POST'])
def predict_heart_disease():
    """Predict heart disease risk"""
    try:
        if model is None or preprocessor is None:
            return jsonify({
                'error': 'Models not loaded. Please retrain models first.',
                'action': 'Run: python train_model.py'
            }), 500
            
        # Get and validate input
        data = request.json
        if not data:
            return jsonify({'error': 'No input data provided'}), 400
        
        required_fields = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 
                          'restecg', 'thalach', 'exang', 'oldpeak', 
                          'slope', 'ca', 'thal']
        
        # Validate all fields present
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'Missing fields: {missing_fields}',
                'required_fields': required_fields
            }), 400
        
        # Convert to numeric and validate
        cleaned_data = {}
        for field in required_fields:
            try:
                cleaned_data[field] = float(data[field])
            except (ValueError, TypeError):
                return jsonify({
                    'error': f'Invalid data type for field "{field}": {data[field]}'
                }), 400
        
        logging.info(f"Processing prediction request")
        
        # Preprocess
        input_df = pd.DataFrame([cleaned_data])
        X, _ = preprocessor.preprocess(input_df, is_training=False)
        logging.info(f"Preprocessed data shape: {X.shape}")
        
        # Get prediction and probabilities safely
        prediction, prob_no_disease, prob_disease = safe_get_probabilities(model, X)
        
        # Calculate metrics
        confidence = max(prob_no_disease, prob_disease)
        risk_percentage = prob_disease * 100
        
        # Determine risk level
        if risk_percentage >= 70:
            risk_level = 'High'
        elif risk_percentage >= 40:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        
        # Build response with proper float conversions
        response = {
            'prediction': int(prediction),
            'risk_level': risk_level,
            'confidence': float(confidence),
            'risk_percentage': float(risk_percentage),
            'probabilities': {
                'no_disease': float(prob_no_disease),  # ← FIXED: individual float conversion
                'disease': float(prob_disease)         # ← FIXED: individual float conversion
            },
            'interpretation': {
                'risk_level': risk_level,
                'recommendation': get_recommendation(risk_level, risk_percentage)
            },
            'model_info': {
                'model_type': type(model).__name__,
                'probability_support': hasattr(model, 'predict_proba')
            }
        }
        
        logging.info(f"✅ Prediction successful: {risk_level} risk ({risk_percentage:.1f}%)")
        return jsonify(response)
        
    except Exception as e:
        logging.error(f"❌ Prediction failed: {e}")
        import traceback
        logging.error(f"Full traceback: {traceback.format_exc()}")
        return jsonify({
            'error': 'Prediction failed',
            'details': str(e)
        }), 500

def get_recommendation(risk_level, risk_percentage):
    """Get health recommendation based on risk level"""
    if risk_level == 'High':
        return f"High risk ({risk_percentage:.1f}%). Please consult a cardiologist immediately."
    elif risk_level == 'Medium':
        return f"Moderate risk ({risk_percentage:.1f}%). Consider lifestyle changes and regular check-ups."
    else:
        return f"Low risk ({risk_percentage:.1f}%). Continue healthy lifestyle and preventive care."

@prediction_bp.route('/health', methods=['GET'])
def health_check():
    """Health check with model information"""
    models_loaded = model is not None and preprocessor is not None
    
    model_info = {}
    if model is not None:
        model_info = {
            'type': type(model).__name__,
            'has_predict_proba': hasattr(model, 'predict_proba'),
            'probability_enabled': getattr(model, 'probability', 'N/A')
        }
    
    return jsonify({
        'status': 'healthy' if models_loaded else 'error',
        'models_loaded': models_loaded,
        'model_info': model_info,
        'files_exist': {
            'model': os.path.exists('data/models/best_model_model.pkl'),
            'preprocessor': os.path.exists('data/models/preprocessor.pkl')
        }
    })

@prediction_bp.route('/reload', methods=['POST'])
def reload_models():
    """Reload models endpoint"""
    success = load_models()
    return jsonify({
        'success': success,
        'message': 'Models reloaded successfully' if success else 'Failed to reload models'
    })
