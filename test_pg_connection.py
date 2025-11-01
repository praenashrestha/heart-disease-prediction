# test_pg_connection.py
import psycopg2
from dotenv import load_dotenv
import os

def test_postgresql_connection():
    load_dotenv()
    
    try:
        # Test direct connection
        conn = psycopg2.connect(
            host="localhost",
            database="heart_disease",
            user="postgres",
            password="praena42767",
            port="5432"
        )
        
        print("✅ Direct PostgreSQL connection successful!")
        
        # Test cursor
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"PostgreSQL version: {version[0]}")
        
        cur.close()
        conn.close()
        
        # Test SQLAlchemy connection
        from sqlalchemy import create_engine
        database_url = os.getenv('DATABASE_URL')
        print(f"DATABASE_URL: {database_url}")
        
        engine = create_engine(database_url)
        connection = engine.connect()
        print("✅ SQLAlchemy connection successful!")
        connection.close()
        
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_postgresql_connection()
