# recreate_tables.py
from app.database.connection import engine, get_db_session
from app.database.models import Base, Doctor, DoctorReview
from sqlalchemy import inspect

def recreate_tables():
    """Drop existing tables and recreate with updated schema"""
    
    try:
        # Check if tables exist
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        if existing_tables:
            print(f"Found existing tables: {existing_tables}")
            print("Dropping existing tables...")
            Base.metadata.drop_all(bind=engine)
            print("✅ Tables dropped successfully!")
        
        # Create tables with new schema
        print("Creating tables with updated schema...")
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully with updated column sizes!")
        
        # Verify table creation
        inspector = inspect(engine)
        new_tables = inspector.get_table_names()
        print(f"Created tables: {new_tables}")
        
        # Show doctor table columns
        if 'doctors' in new_tables:
            columns = inspector.get_columns('doctors')
            print("\nDoctor table columns:")
            for col in columns:
                print(f"  {col['name']}: {col['type']}")
                
    except Exception as e:
        print(f"Error recreating tables: {e}")

if __name__ == "__main__":
    recreate_tables()
