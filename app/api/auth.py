# app/api/auth.py
from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required,
    get_jwt_identity, set_access_cookies, set_refresh_cookies,
    unset_jwt_cookies
)
from app.database.models import User
from app.database.connection import get_db_session
from datetime import datetime, timedelta
import re
import logging

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, "Valid password"

def create_tokens_response(user, message="Success"):
    """Create response with JWT tokens in both cookies AND response body"""
    # Create JWT tokens
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            'email': user.email,
            'firstName': user.first_name,
            'lastName': user.last_name
        }
    )
    
    refresh_token = create_refresh_token(identity=str(user.id))
    
    # Create response data including tokens in response body
    response_data = {
        'message': message,
        'user': {
            'id': user.id,
            'firstName': user.first_name,
            'lastName': user.last_name,
            'email': user.email,
            'location': user.location
        },
        'tokens': {                           # ← Add tokens to response body
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'expires_in': 86400  # 24 hours in seconds
        }
    }
    
    response = make_response(jsonify(response_data))
    
    # ALSO set JWT tokens as HttpOnly cookies for automatic inclusion
    set_access_cookies(response, access_token)
    set_refresh_cookies(response, refresh_token)
    
    logging.info(f"JWT tokens created for user: {user.email}")
    
    return response

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Register a new user and return JWT tokens"""
    try:
        data = request.json
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validation (keep your existing validation logic)
        required_fields = [
            'firstName', 'lastName', 'email', 'birthDate', 
            'location', 'longitude', 'latitude', 'password', 'passwordConfirm'
        ]
        
        missing_fields = [field for field in required_fields if field not in data or not data[field]]
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {missing_fields}'
            }), 400
        
        email = data['email'].lower().strip()
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        password = data['password']
        password_confirm = data['passwordConfirm']
        
        if password != password_confirm:
            return jsonify({'error': 'Passwords do not match'}), 400
        
        is_valid, message = validate_password(password)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Validate birth date
        try:
            birth_date = datetime.strptime(data['birthDate'], '%Y-%m-%d').date()
            today = datetime.now().date()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            if age < 13:
                return jsonify({'error': 'User must be at least 13 years old'}), 400
        except ValueError:
            return jsonify({'error': 'Invalid birthDate format. Use YYYY-MM-DD'}), 400
        
        # Validate coordinates
        try:
            longitude = float(data['longitude'])
            latitude = float(data['latitude'])
            
            if not (-180 <= longitude <= 180):
                return jsonify({'error': 'Longitude must be between -180 and 180'}), 400
            if not (-90 <= latitude <= 90):
                return jsonify({'error': 'Latitude must be between -90 and 90'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid longitude or latitude values'}), 400
        
        # Database operations
        session = get_db_session()
        try:
            existing_user = session.query(User).filter(User.email == email).first()
            if existing_user:
                return jsonify({'error': 'Email already registered'}), 409
            
            # Create new user
            new_user = User(
                first_name=data['firstName'].strip(),
                last_name=data['lastName'].strip(),
                email=email,
                birth_date=birth_date,
                location=data['location'].strip(),
                longitude=longitude,
                latitude=latitude
            )
            
            new_user.set_password(password)
            
            session.add(new_user)
            session.commit()
            
            logging.info(f"New user registered: {email}")
            
            # Create response with JWT tokens in cookies AND response body
            return create_tokens_response(new_user, "User registered successfully"), 201
            
        except Exception as e:
            session.rollback()
            logging.error(f"Database error during signup: {e}")
            return jsonify({'error': 'Registration failed. Please try again.'}), 500
            
        finally:
            session.close()
            
    except Exception as e:
        logging.error(f"Signup error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user login and return JWT tokens"""
    try:
        data = request.json
        
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({'error': 'Email and password required'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        session = get_db_session()
        try:
            user = session.query(User).filter(User.email == email).first()
            
            if user and user.check_password(password):
                logging.info(f"User logged in: {email}")
                
                # Create response with JWT tokens in cookies AND response body
                return create_tokens_response(user, "Login successful"), 200
            else:
                return jsonify({'error': 'Invalid email or password'}), 401
                
        finally:
            session.close()
            
    except Exception as e:
        logging.error(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user by clearing JWT cookies"""
    try:
        response = make_response(jsonify({
            'message': 'Logout successful',
            'tokens': {
                'access_token': None,
                'refresh_token': None,
                'token_type': None
            }
        }))
        unset_jwt_cookies(response)
        logging.info("User logged out - JWT cookies cleared")
        return response, 200
    except Exception as e:
        logging.error(f"Logout error: {e}")
        return jsonify({'error': 'Logout failed'}), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token using refresh token"""
    try:
        current_user_id = get_jwt_identity()
        
        # Create new access token
        access_token = create_access_token(identity=current_user_id)
        
        response_data = {
            'message': 'Token refreshed',
            'tokens': {
                'access_token': access_token,
                'token_type': 'Bearer',
                'expires_in': 86400  # 24 hours
            }
        }
        
        response = make_response(jsonify(response_data))
        set_access_cookies(response, access_token)
        
        return response, 200
        
    except Exception as e:
        logging.error(f"Token refresh error: {e}")
        return jsonify({'error': 'Token refresh failed'}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile (protected route)"""
    try:
        current_user_id = get_jwt_identity()
        
        session = get_db_session()
        try:
            user = session.query(User).filter(User.id == int(current_user_id)).first()
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            return jsonify({
                'user': user.to_dict()
            }), 200
            
        finally:
            session.close()
            
    except Exception as e:
        logging.error(f"Profile error: {e}")
        return jsonify({'error': 'Failed to fetch profile'}), 500

@auth_bp.route('/check-auth', methods=['GET'])
@jwt_required()
def check_auth():
    """Check if user is authenticated"""
    try:
        current_user_id = get_jwt_identity()
        return jsonify({
            'authenticated': True,
            'user_id': current_user_id
        }), 200
    except Exception as e:
        return jsonify({'authenticated': False}), 401

@auth_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    """Get all users (admin endpoint)"""
    session = get_db_session()
    try:
        users = session.query(User).all()
        return jsonify([user.to_dict() for user in users]), 200
    finally:
        session.close()
