# init_database.py
from app.database.connection import create_tables, get_db_session
from app.database.models import Doctor, DoctorReview

def initialize_database():
    """Initialize database with tables"""
    print("Creating database tables...")
    create_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    initialize_database()
