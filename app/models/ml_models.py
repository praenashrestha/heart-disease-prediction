# app/models/ml_models.py
import warnings
warnings.filterwarnings('ignore')

try:
    import mlflow
    import mlflow.sklearn
    MLFLOW_AVAILABLE = True
except ImportError:
    MLFLOW_AVAILABLE = False
    print("MLflow not available, continuing without tracking")

from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import GridSearchCV, cross_val_score
import joblib
import numpy as np

class HeartDiseaseMLPipeline:
    def __init__(self):
        # ALL MODELS CONFIGURED FOR PROBABILITY SUPPORT
        self.models = {
            'random_forest': RandomForestClassifier(random_state=42),
            'knn': KNeighborsClassifier(),
            'decision_tree': DecisionTreeClassifier(random_state=42),
            'logistic_regression': LogisticRegression(random_state=42, max_iter=1000),
            'svm': SVC(random_state=42, probability=True)  # ENABLED PROBABILITY
        }
        
        self.param_grids = {
            'random_forest': {
                'n_estimators': [100, 200],
                'max_depth': [10, 20],
                'min_samples_split': [2, 5]
            },
            'knn': {
                'n_neighbors': [3, 5, 7],
                'weights': ['uniform', 'distance']
            },
            'decision_tree': {
                'max_depth': [10, 20],
                'min_samples_split': [2, 5, 10]
            },
            'logistic_regression': {
                'C': [0.1, 1, 10],
                'penalty': ['l2'],
                'solver': ['liblinear']
            },
            'svm': {
                'C': [0.1, 1, 10],
                'kernel': ['rbf', 'linear'],
                'probability': [True]  # FORCE PROBABILITY=TRUE
            }
        }
        
        self.best_models = {}
        
    def train_and_evaluate(self, X_train, X_test, y_train, y_test):
        """Train all models with probability support"""
        
        if MLFLOW_AVAILABLE:
            try:
                mlflow.set_experiment("heart_disease_prediction")
            except Exception:
                print("Could not set MLflow experiment, continuing without tracking")
        
        results = {}
        
        for model_name, model in self.models.items():
            print(f"Training {model_name}...")
            
            if MLFLOW_AVAILABLE:
                try:
                    run = mlflow.start_run(run_name=model_name)
                except Exception:
                    run = None
            else:
                run = None
            
            try:
                # Hyperparameter tuning
                grid_search = GridSearchCV(
                    model, 
                    self.param_grids[model_name], 
                    cv=3,
                    scoring='f1',  # Use F1 for imbalanced data
                    n_jobs=1
                )
                
                grid_search.fit(X_train, y_train)
                best_model = grid_search.best_estimator_
                
                # Verify probability support after training
                if hasattr(best_model, 'predict_proba'):
                    prob_support = True
                    # Test probability functionality
                    test_proba = best_model.predict_proba(X_test[:1])
                    print(f"  ✅ {model_name} probability support verified")
                else:
                    prob_support = False
                    print(f"  ❌ {model_name} no probability support")
                
                # Predictions
                y_pred = best_model.predict(X_test)
                
                if prob_support:
                    y_pred_proba = best_model.predict_proba(X_test)[:, 1]
                else:
                    y_pred_proba = y_pred.astype(float)
                
                # Calculate metrics
                metrics = {}
                try:
                    metrics['accuracy'] = accuracy_score(y_test, y_pred)
                    metrics['precision'] = precision_score(y_test, y_pred, zero_division=0)
                    metrics['recall'] = recall_score(y_test, y_pred, zero_division=0)
                    metrics['f1_score'] = f1_score(y_test, y_pred, zero_division=0)
                    
                    if len(np.unique(y_test)) > 1:
                        metrics['roc_auc'] = roc_auc_score(y_test, y_pred_proba)
                    else:
                        metrics['roc_auc'] = 0.0
                except Exception as e:
                    print(f"Error calculating metrics for {model_name}: {e}")
                    metrics = {'accuracy': 0.0, 'precision': 0.0, 'recall': 0.0, 'f1_score': 0.0, 'roc_auc': 0.0}
                
                # Cross-validation
                try:
                    cv_scores = cross_val_score(best_model, X_train, y_train, cv=3, scoring='f1')
                    metrics['cv_f1_mean'] = cv_scores.mean()
                    metrics['cv_f1_std'] = cv_scores.std()
                except Exception:
                    metrics['cv_f1_mean'] = metrics['f1_score']
                    metrics['cv_f1_std'] = 0.0
                
                # Log to MLflow if available
                if run is not None:
                    try:
                        mlflow.log_params(grid_search.best_params_)
                        mlflow.log_metrics(metrics)
                        mlflow.log_metric("probability_support", 1.0 if prob_support else 0.0)
                        mlflow.sklearn.log_model(best_model, f"{model_name}_model")
                    except Exception as e:
                        print(f"MLflow logging error: {e}")
                
                # Store results
                results[model_name] = {
                    'model': best_model,
                    'metrics': metrics,
                    'best_params': grid_search.best_params_,
                    'probability_support': prob_support
                }
                
                self.best_models[model_name] = best_model
                
                print(f"  Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1_score']:.4f}, Prob: {'✅' if prob_support else '❌'}")
                
            except Exception as e:
                print(f"  ❌ Error training {model_name}: {e}")
                continue
            
            finally:
                if run is not None:
                    try:
                        mlflow.end_run()
                    except Exception:
                        pass
        
        return results
    
    def select_best_model(self, results):
        """Select best model prioritizing probability support"""
        if not results:
            print("No models trained successfully")
            return None, None
        
        # Prioritize models with probability support
        prob_models = {k: v for k, v in results.items() if v.get('probability_support', False)}
        
        if prob_models:
            print(f"Found {len(prob_models)} models with probability support")
            best_model_name = max(prob_models.keys(), key=lambda k: prob_models[k]['metrics']['f1_score'])
            best_model = prob_models[best_model_name]['model']
            print(f"✅ Selected {best_model_name} (F1: {prob_models[best_model_name]['metrics']['f1_score']:.4f}) - Has probability support")
        else:
            print("⚠️ No models with probability support found, selecting best overall")
            best_model_name = max(results.keys(), key=lambda k: results[k]['metrics']['f1_score'])
            best_model = results[best_model_name]['model']
            print(f"Selected {best_model_name} (F1: {results[best_model_name]['metrics']['f1_score']:.4f}) - No probability support")
        
        return best_model_name, best_model
    
    def save_model(self, model, model_name, filepath):
        """Save the best model"""
        try:
            joblib.dump(model, f"{filepath}/{model_name}_model.pkl")
            print(f"✅ Model saved: {filepath}/{model_name}_model.pkl")
        except Exception as e:
            print(f"❌ Error saving model: {e}")
        
    def predict_with_confidence(self, model, X):
        """Make predictions with confidence scores"""
        try:
            predictions = model.predict(X)
            
            if hasattr(model, 'predict_proba'):
                probabilities = model.predict_proba(X)
                confidence_scores = np.max(probabilities, axis=1)
                print(f"✅ Using predict_proba for confidence")
            else:
                probabilities = np.column_stack([1-predictions, predictions])
                confidence_scores = np.abs(predictions - 0.5) + 0.5
                print(f"⚠️ Using fallback probability estimation")
            
            return predictions, confidence_scores, probabilities
        except Exception as e:
            print(f"❌ Prediction error: {e}")
            return None, None, None
