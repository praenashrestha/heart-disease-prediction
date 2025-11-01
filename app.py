# app.py
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager  # Add this import
from app.api.prediction import prediction_bp
from app.api.recommendation import recommendation_bp
from app.api.doctors import doctor_bp
from app.api.auth import auth_bp
from app.database.connection import create_tables
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta  # Keep this import
import logging

# Load environment variables
load_dotenv()

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Enable CORS for credentials (cookies)
    CORS(app, supports_credentials=True, 
         origins=["http://localhost:5173", "http://127.0.0.1:5173"])
    
    # Flask configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # JWT Configuration for Cookies
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-string')
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_COOKIE_SECURE'] = os.getenv('FLASK_ENV') == 'production'
    app.config['JWT_ACCESS_COOKIE_PATH'] = '/'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = False
    app.config['JWT_COOKIE_SAMESITE'] = 'Lax'
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)      # Fixed: Use timedelta directly
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=7)       # Fixed: Use timedelta directly
    
    # Initialize JWT Manager
    jwt = JWTManager(app)
    
    # JWT Error Handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization token required'}), 401
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Register API blueprints
    app.register_blueprint(prediction_bp, url_prefix='/api/v1')
    app.register_blueprint(recommendation_bp, url_prefix='/api/v1')
    app.register_blueprint(doctor_bp, url_prefix='/api/v1/doctor')
    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    
    # Database setup
    try:
        create_tables()
        logger.info("✅ Database tables ready")
    except Exception as e:
        logger.warning(f"⚠️ Database setup warning: {e}")
    
    # Root endpoint
    @app.route('/')
    def home():
        return jsonify({
            'message': 'Heart Disease Prediction & Doctor Recommendation System',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'home': '/',
                'status': '/api/v1/status',
                'health_check': '/api/v1/health',
                'predict': '/api/v1/predict',
                'recommend': '/api/v1/recommend',
                'doctor_details': '/api/v1/doctor/<id>',
                'signup': '/api/v1/auth/signup',
                'login': '/api/v1/auth/login',
                'logout': '/api/v1/auth/logout',
                'profile': '/api/v1/auth/profile',
                'users': '/api/v1/auth/users'
            }
        })
    
    # Status endpoint
    @app.route('/api/v1/status')
    def status():
        try:
            # Check if models exist
            model_files = ['data/models/best_model_model.pkl', 'data/models/preprocessor.pkl']
            models_loaded = all(os.path.exists(f) for f in model_files)
            
            # Check database connection
            from app.database.connection import get_db_session
            from app.database.models import Doctor
            session = get_db_session()
            doctor_count = session.query(Doctor).count()
            session.close()
            
            return jsonify({
                'api_status': 'healthy',
                'database_status': 'connected',
                'models_loaded': models_loaded,
                'doctors_in_database': doctor_count,
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            return jsonify({
                'api_status': 'error',
                'error': str(e)
            }), 500
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    
    # Get configuration from environment
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    print("🏥 Starting Heart Disease Prediction & Doctor Recommendation System")
    print("=" * 70)
    print(f"🌐 Server starting on http://{host}:{port}")
    print(f"🔧 Debug mode: {debug}")
    print("🍪 JWT tokens will be stored in HttpOnly cookies")
    print()
    print("📊 Available Endpoints:")
    print(f"   GET  http://localhost:{port}/                    - Home & API info")
    print(f"   GET  http://localhost:{port}/api/v1/status       - System status")
    print(f"   GET  http://localhost:{port}/api/v1/health       - Health check")
    print(f"   POST http://localhost:{port}/api/v1/predict      - Heart disease prediction")
    print(f"   POST http://localhost:{port}/api/v1/recommend    - Doctor recommendations")
    print(f"   GET  http://localhost:{port}/api/v1/doctor/<id>  - Doctor details")
    print(f"   POST http://localhost:{port}/api/v1/auth/signup  - User registration")
    print(f"   POST http://localhost:{port}/api/v1/auth/login   - User login")
    print(f"   POST http://localhost:{port}/api/v1/auth/logout  - User logout")
    print(f"   GET  http://localhost:{port}/api/v1/auth/profile - User profile")
    print(f"   GET  http://localhost:{port}/api/v1/auth/users   - Get all users")
    print()
    print("🚀 Starting server...")
    print("=" * 70)
    
    # Start the Flask development server
    app.run(host=host, port=port, debug=debug)
