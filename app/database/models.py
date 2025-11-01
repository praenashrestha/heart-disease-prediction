# app/database/models.py
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

Base = declarative_base()

class Doctor(Base):
    __tablename__ = 'doctors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)  # Increased from default
    specialization = Column(String(100), nullable=False)  # Increased for long specializations
    hospital = Column(String(200), nullable=False)  # Increased for long hospital names
    address = Column(Text, nullable=False)  # Using Text for addresses
    city = Column(String(100), nullable=False)  # Increased
    state = Column(String(100), nullable=False)  # Increased
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    phone = Column(String(50))  # Increased from 20 to 50
    email = Column(String(200))  # Increased for long emails
    years_experience = Column(Integer)
    consultation_fee = Column(Float)
    available_days = Column(Text)  # Changed from String(20) to Text for JSON data
    rating = Column(Float, default=0.0)
    total_reviews = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    reviews = relationship("DoctorReview", back_populates="doctor")
    appointments = relationship("Appointment", back_populates="doctor")

class DoctorReview(Base):
    __tablename__ = 'doctor_reviews'
    
    id = Column(Integer, primary_key=True)
    doctor_id = Column(Integer, ForeignKey('doctors.id'), nullable=False)
    patient_name = Column(String(200))  # Increased
    rating = Column(Integer, nullable=False)  # 1-5 scale
    punctuality_rating = Column(Integer)  # 1-5 scale
    knowledge_rating = Column(Integer)  # 1-5 scale
    helpfulness_rating = Column(Integer)  # 1-5 scale
    review_text = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    doctor = relationship("Doctor", back_populates="reviews")

class Appointment(Base):
    __tablename__ = 'appointments'
    
    id = Column(Integer, primary_key=True)
    doctor_id = Column(Integer, ForeignKey('doctors.id'), nullable=False)
    patient_email = Column(String(200), nullable=False)  # Increased
    appointment_date = Column(DateTime, nullable=False)
    status = Column(String(50), default='scheduled')  # Increased
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    doctor = relationship("Doctor", back_populates="appointments")

class PredictionHistory(Base):
    __tablename__ = 'prediction_history'
    
    id = Column(Integer, primary_key=True)
    patient_email = Column(String(200), nullable=False)  # Increased
    prediction_result = Column(Integer, nullable=False)  # 0 or 1
    risk_percentage = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    input_data = Column(Text)  # JSON string of input features
    recommended_doctors = Column(Text)  # JSON string of recommended doctor IDs
    created_at = Column(DateTime, default=datetime.utcnow)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    birth_date = Column(Date, nullable=False)  # Date is now properly imported
    location = Column(String(100), nullable=True)
    longitude = Column(Float, nullable=True)
    latitude = Column(Float, nullable=True)
    password_hash = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches the hashed password"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert User object to dictionary"""
        return {
            'id': self.id,
            'firstName': self.first_name,
            'lastName': self.last_name,
            'email': self.email,
            'birthDate': self.birth_date.isoformat() if self.birth_date else None,
            'location': self.location,
            'longitude': self.longitude,
            'latitude': self.latitude,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }