# train_model.py
import pandas as pd
from sklearn.model_selection import train_test_split
from app.utils.preprocessing import HeartDiseasePreprocessor
from app.models.ml_models import HeartDiseaseMLPipeline
import os
import numpy as np

def main():
    print("Starting Heart Disease Model Training...")
    
    # Load data
    preprocessor = HeartDiseasePreprocessor()
    
    try:
        data = preprocessor.load_data('data/raw/heart.csv')
        print(f"✅ Loaded {len(data)} samples")
        print(f"Target distribution:\n{data['target'].value_counts()}")
        print(f"Target distribution (%):\n{data['target'].value_counts(normalize=True)*100}")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Check for class imbalance
    target_counts = data['target'].value_counts()
    if target_counts.min() / target_counts.max() < 0.3:
        print("⚠️ Warning: Significant class imbalance detected")
    
    # Preprocess data
    try:
        X, y = preprocessor.preprocess(data, is_training=True)
        print(f"✅ Preprocessing complete")
        print(f"Features shape: {X.shape}")
        print(f"Features: {list(X.columns)}")
    except Exception as e:
        print(f"❌ Preprocessing error: {e}")
        return
    
    # Split data with stratification
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training samples: {len(X_train)} (Class 0: {sum(y_train==0)}, Class 1: {sum(y_train==1)})")
    print(f"Test samples: {len(X_test)} (Class 0: {sum(y_test==0)}, Class 1: {sum(y_test==1)})")
    
    # Train models
    ml_pipeline = HeartDiseaseMLPipeline()
    results = ml_pipeline.train_and_evaluate(X_train, X_test, y_train, y_test)
    
    if not results:
        print("❌ No models trained successfully")
        return
    
    # Select best model WITH PROBABILITY SUPPORT
    print("\n" + "="*50)
    print("SELECTING BEST MODEL WITH PROBABILITY SUPPORT")
    print("="*50)
    
    # Prefer models with natural probability support
    probability_models = ['logistic_regression', 'random_forest', 'decision_tree', 'knn']
    best_prob_model = None
    best_prob_score = 0
    
    for model_name in probability_models:
        if model_name in results:
            f1_score = results[model_name]['metrics']['f1_score']
            print(f"{model_name}: F1 = {f1_score:.4f}")
            if f1_score > best_prob_score:
                best_prob_score = f1_score
                best_prob_model = model_name
    
    if best_prob_model:
        best_model_name = best_prob_model
        best_model = results[best_prob_model]['model']
        print(f"✅ Selected {best_model_name} (F1: {best_prob_score:.4f}) for probability support")
    else:
        # Fallback to best overall model
        best_model_name, best_model = ml_pipeline.select_best_model(results)
        print(f"⚠️ Using {best_model_name} but may lack probability support")
    
    if best_model is None:
        print("❌ No best model selected")
        return
    
    # Test model with different risk profiles
    print("\n" + "="*50)
    print("TESTING MODEL WITH DIFFERENT RISK PROFILES")
    print("="*50)
    
    # Test cases with varying risk levels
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
    
    # Test predictions
    for risk_type, test_data in test_cases:
        test_df = pd.DataFrame([test_data])
        X_test_sample, _ = preprocessor.preprocess(test_df, is_training=False)
        pred = best_model.predict(X_test_sample)[0]
        
        if hasattr(best_model, 'predict_proba'):
            proba = best_model.predict_proba(X_test_sample)  # Shape: (1, 2)
            disease_prob = proba[7] if len(proba) > 1 else 0.5
        else:
            disease_prob = 0.8 if pred == 1 else 0.2
            
        print(f"{risk_type} Patient:")
        print(f"  Prediction: {pred} ({'Disease' if pred == 1 else 'No Disease'})")
        print(f"  Disease Probability: {disease_prob:.3f} ({disease_prob*100:.1f}%)")
    
    # Save best model and preprocessor
    os.makedirs('data/models', exist_ok=True)
    ml_pipeline.save_model(best_model, 'best_model', 'data/models')
    preprocessor.save_preprocessor('data/models/preprocessor.pkl')
    
    print(f"\n✅ Best model ({best_model_name}) saved to data/models/")
    print("✅ Training completed successfully!")
    
    # Print final summary
    print("\n" + "="*50)
    print("TRAINING RESULTS SUMMARY")
    print("="*50)
    for model_name, result in results.items():
        metrics = result['metrics']
        prob_support = "✅" if model_name in probability_models else "❌"
        print(f"{model_name} (Prob: {prob_support}):")
        print(f"  Accuracy: {metrics['accuracy']:.4f}")
        print(f"  F1 Score: {metrics['f1_score']:.4f}")
        print(f"  Precision: {metrics['precision']:.4f}")
        print(f"  Recall: {metrics['recall']:.4f}")

if __name__ == "__main__":
    main()
