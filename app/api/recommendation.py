# app/api/recommendation.py
from flask import Blueprint, request, jsonify
from app.models.recommendation import DoctorRecommendationSystem
from app.database.connection import get_db_session
import logging

recommendation_bp = Blueprint('recommendation', __name__)

@recommendation_bp.route('/recommend', methods=['POST'])
def recommend_doctors():
    """Get doctor recommendations based on prediction results"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['risk_level', 'risk_percentage', 'patient_location']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate patient location
        if not isinstance(data['patient_location'], list) or len(data['patient_location']) != 2:
            return jsonify({'error': 'patient_location must be [latitude, longitude]'}), 400
        
        # Get database session
        db_session = get_db_session()
        
        # Create recommendation system
        rec_system = DoctorRecommendationSystem(db_session)
        
        # Get recommendations
        recommendations = rec_system.recommend_doctors(
            risk_level=data['risk_level'],
            risk_percentage=data['risk_percentage'],
            patient_location=data['patient_location'],
            limit=data.get('limit', 5)
        )
        
        response = {
            'recommendations': recommendations,
            'total_found': len(recommendations),
            'search_criteria': {
                'risk_level': data['risk_level'],
                'risk_percentage': data['risk_percentage'],
                'patient_location': data['patient_location']
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        logging.error(f"Recommendation error: {e}")
        return jsonify({'error': 'Recommendation failed'}), 500

@recommendation_bp.route('/doctor/<int:doctor_id>', methods=['GET'])
def get_doctor_details(doctor_id):
    """Get detailed information about a specific doctor"""
    try:
        db_session = get_db_session()
        
        from app.database.models import Doctor
        doctor = db_session.query(Doctor).filter(Doctor.id == doctor_id).first()
        
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        rec_system = DoctorRecommendationSystem(db_session)
        detailed_ratings = rec_system.get_detailed_ratings(doctor)
        
        doctor_details = {
            'id': doctor.id,
            'name': doctor.name,
            'specialization': doctor.specialization,
            'hospital': doctor.hospital,
            'address': doctor.address,
            'city': doctor.city,
            'state': doctor.state,
            'phone': doctor.phone,
            'email': doctor.email,
            'years_experience': doctor.years_experience,
            'consultation_fee': doctor.consultation_fee,
            'rating': doctor.rating,
            'total_reviews': doctor.total_reviews,
            'detailed_ratings': detailed_ratings
        }
        
        return jsonify(doctor_details)
        
    except Exception as e:
        logging.error(f"Doctor details error: {e}")
        return jsonify({'error': 'Failed to get doctor details'}), 500
