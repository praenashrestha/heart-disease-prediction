# app/database/connection.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.models import Base
import os

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:praena42767@localhost/heart_disease')

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)

def get_db_session():
    """Get database session"""
    return SessionLocal()

# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'postgresql://postgres:praena42767@localhost/heart_disease'
    MLFLOW_TRACKING_URI = os.environ.get('MLFLOW_TRACKING_URI') or 'sqlite:///mlflow.db'
    
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
