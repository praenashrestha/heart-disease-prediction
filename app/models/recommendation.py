# app/models/recommendation.py
import numpy as np
import pandas as pd
from sqlalchemy.orm import sessionmaker
from app.database.models import Doctor, DoctorReview
from geopy.distance import geodesic
import json

class DoctorRecommendationSystem:
    def __init__(self, db_session):
        self.db_session = db_session
        self.weights = {
            'specialty_match': 0.35,
            'distance': 0.25,
            'rating': 0.20,
            'experience': 0.10,
            'availability': 0.10
        }
        
    def calculate_specialty_score(self, doctor, risk_level, risk_percentage):
        """Calculate specialty matching score based on risk level"""
        specialty_scores = {
            'cardiology': 0.8,
            'interventional_cardiology': 1.0,
            'cardiac_electrophysiology': 0.9,
            'preventive_cardiology': 0.7,
            'general_medicine': 0.4
        }
        
        base_score = specialty_scores.get(doctor.specialization, 0.5)
        
        # Boost score for high-risk patients needing specialists
        if risk_level == 'High' and risk_percentage > 70:
            if doctor.specialization in ['interventional_cardiology', 'cardiac_electrophysiology']:
                base_score *= 1.2
        elif risk_level == 'Low' and risk_percentage < 30:
            if doctor.specialization == 'preventive_cardiology':
                base_score *= 1.1
                
        return min(base_score, 1.0)
    
    def calculate_distance_score(self, doctor_lat, doctor_lng, patient_lat, patient_lng, max_distance=50):
        """Calculate distance-based score"""
        try:
            distance = geodesic((patient_lat, patient_lng), (doctor_lat, doctor_lng)).kilometers
            if distance > max_distance:
                return 0.0
            return 1.0 - (distance / max_distance)
        except:
            return 0.5  # Default score if coordinates are invalid
    
    def calculate_rating_score(self, doctor):
        """Calculate rating-based score"""
        if doctor.total_reviews == 0:
            return 0.5  # Default for new doctors
        
        # Weight ratings by number of reviews
        confidence_factor = min(doctor.total_reviews / 50, 1.0)  # Full confidence at 50+ reviews
        base_rating = doctor.rating / 5.0  # Normalize to 0-1
        
        return base_rating * confidence_factor + 0.3 * (1 - confidence_factor)
    
    def calculate_experience_score(self, doctor):
        """Calculate experience-based score"""
        years = doctor.years_experience or 0
        # Normalize to 0-1 scale, with 20+ years being maximum
        return min(years / 20.0, 1.0)
    
    def calculate_availability_score(self, doctor):
        """Calculate availability-based score"""
        try:
            available_days = json.loads(doctor.available_days) if doctor.available_days else []
            # More available days = higher score
            return len(available_days) / 7.0
        except:
            return 0.5
    
    def get_detailed_ratings(self, doctor):
        """Get detailed ratings breakdown"""
        reviews = self.db_session.query(DoctorReview).filter(
            DoctorReview.doctor_id == doctor.id
        ).all()
        
        if not reviews:
            return {
                'punctuality': 0.0,
                'knowledge': 0.0,
                'helpfulness': 0.0,
                'total_reviews': 0
            }
        
        return {
            'punctuality': np.mean([r.punctuality_rating for r in reviews if r.punctuality_rating]),
            'knowledge': np.mean([r.knowledge_rating for r in reviews if r.knowledge_rating]),
            'helpfulness': np.mean([r.helpfulness_rating for r in reviews if r.helpfulness_rating]),
            'total_reviews': len(reviews)
        }
    
    def recommend_doctors(self, risk_level, risk_percentage, patient_location, limit=5):
        """Main recommendation function"""
        patient_lat, patient_lng = patient_location
        
        # Get all doctors
        doctors = self.db_session.query(Doctor).all()
        
        recommendations = []
        
        for doctor in doctors:
            # Calculate individual scores
            specialty_score = self.calculate_specialty_score(doctor, risk_level, risk_percentage)
            distance_score = self.calculate_distance_score(
                doctor.latitude, doctor.longitude, patient_lat, patient_lng
            )
            rating_score = self.calculate_rating_score(doctor)
            experience_score = self.calculate_experience_score(doctor)
            availability_score = self.calculate_availability_score(doctor)
            
            # Calculate weighted total score
            total_score = (
                specialty_score * self.weights['specialty_match'] +
                distance_score * self.weights['distance'] +
                rating_score * self.weights['rating'] +
                experience_score * self.weights['experience'] +
                availability_score * self.weights['availability']
            )
            
            # Get detailed ratings
            detailed_ratings = self.get_detailed_ratings(doctor)
            
            # Calculate distance in km
            distance_km = geodesic((patient_lat, patient_lng), 
                                 (doctor.latitude, doctor.longitude)).kilometers
            
            recommendation = {
                'doctor_id': doctor.id,
                'name': doctor.name,
                'specialization': doctor.specialization,
                'hospital': doctor.hospital,
                'address': doctor.address,
                'city': doctor.city,
                'phone': doctor.phone,
                'email': doctor.email,
                'years_experience': doctor.years_experience or 0,
                'consultation_fee': doctor.consultation_fee or 0,
                'rating': doctor.rating,
                'total_reviews': doctor.total_reviews,
                'distance_km': round(distance_km, 2),
                'total_score': round(total_score, 3),
                'score_breakdown': {
                    'specialty_match': round(specialty_score, 3),
                    'distance': round(distance_score, 3),
                    'rating': round(rating_score, 3),
                    'experience': round(experience_score, 3),
                    'availability': round(availability_score, 3)
                },
                'detailed_ratings': detailed_ratings
            }
            
            recommendations.append(recommendation)
        
        # Sort by total score and return top recommendations
        recommendations.sort(key=lambda x: x['total_score'], reverse=True)
        return recommendations[:limit]
