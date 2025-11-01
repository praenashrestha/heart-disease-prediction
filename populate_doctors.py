# populate_doctors.py
from app.database.connection import get_db_session, create_tables
from app.database.models import Doctor, DoctorReview
import json
from datetime import datetime

def create_sample_doctors_data():
    """Create sample doctors data for Nepal region"""
    
    doctors_data = [
        {
            'name': 'Dr. Rajesh Sharma',
            'specialization': 'interventional_cardiology',
            'hospital': 'Norvic International Hospital',
            'address': 'Thapathali, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.6915,
            'longitude': 85.3234,
            'phone': '+977-1-4258554',
            'email': 'rajesh.sharma@norvic.com.np',
            'years_experience': 18,
            'consultation_fee': 2500.0,
            'available_days': json.dumps(['Monday', 'Tuesday', 'Wednesday', 'Friday']),
            'rating': 4.8,
            'total_reviews': 142
        },
        {
            'name': 'Dr. Sunita Poudel',
            'specialization': 'cardiology',
            'hospital': 'Tribhuvan University Teaching Hospital',
            'address': 'Maharajgunj, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.7394,
            'longitude': 85.3336,
            'phone': '+977-1-4412404',
            'email': 'sunita.poudel@tuth.org.np',
            'years_experience': 15,
            'consultation_fee': 1800.0,
            'available_days': json.dumps(['Monday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.6,
            'total_reviews': 89
        },
        {
            'name': 'Dr. Amrit Karki',
            'specialization': 'cardiac_electrophysiology',
            'hospital': 'Sahid Gangalal National Heart Centre',
            'address': 'Bansbari, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.7518,
            'longitude': 85.3462,
            'phone': '+977-1-4371322',
            'email': 'amrit.karki@sgnhc.org.np',
            'years_experience': 22,
            'consultation_fee': 3000.0,
            'available_days': json.dumps(['Tuesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.9,
            'total_reviews': 176
        },
        {
            'name': 'Dr. Maya Thapa',
            'specialization': 'preventive_cardiology',
            'hospital': 'Dhulikhel Hospital',
            'address': 'Dhulikhel, Kavre',
            'city': 'Dhulikhel',
            'state': 'Bagmati Province',
            'latitude': 27.6219,
            'longitude': 85.5539,
            'phone': '+977-11-490497',
            'email': 'maya.thapa@dhulikhelhospital.org',
            'years_experience': 12,
            'consultation_fee': 1500.0,
            'available_days': json.dumps(['Monday', 'Tuesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.5,
            'total_reviews': 67
        },
        {
            'name': 'Dr. Bikash Shrestha',
            'specialization': 'cardiology',
            'hospital': 'Patan Hospital',
            'address': 'Lagankhel, Lalitpur',
            'city': 'Lalitpur',
            'state': 'Bagmati Province',
            'latitude': 27.6588,
            'longitude': 85.3247,
            'phone': '+977-1-5522266',
            'email': 'bikash.shrestha@patnhospital.org.np',
            'years_experience': 16,
            'consultation_fee': 2000.0,
            'available_days': json.dumps(['Monday', 'Wednesday', 'Thursday', 'Friday']),
            'rating': 4.7,
            'total_reviews': 98
        },
        {
            'name': 'Dr. Anita Rai',
            'specialization': 'interventional_cardiology',
            'hospital': 'Grande International Hospital',
            'address': 'Dhapasi, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.7518,
            'longitude': 85.3008,
            'phone': '+977-1-5159266',
            'email': 'anita.rai@grandehosp.com',
            'years_experience': 14,
            'consultation_fee': 2200.0,
            'available_days': json.dumps(['Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.6,
            'total_reviews': 83
        },
        {
            'name': 'Dr. Ramesh Adhikari',
            'specialization': 'general_medicine',
            'hospital': 'Civil Service Hospital',
            'address': 'Minbhawan, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.6991,
            'longitude': 85.3161,
            'phone': '+977-1-4412171',
            'email': 'ramesh.adhikari@csh.gov.np',
            'years_experience': 10,
            'consultation_fee': 1200.0,
            'available_days': json.dumps(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.3,
            'total_reviews': 45
        },
        {
            'name': 'Dr. Sita Devi Maharjan',
            'specialization': 'cardiology',
            'hospital': 'Nepal Medical College',
            'address': 'Attarkhel, Gokarneshwar',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.7724,
            'longitude': 85.3773,
            'phone': '+977-1-4911008',
            'email': 'sita.maharjan@nmcth.edu',
            'years_experience': 20,
            'consultation_fee': 1800.0,
            'available_days': json.dumps(['Monday', 'Tuesday', 'Thursday', 'Friday']),
            'rating': 4.5,
            'total_reviews': 112
        },
        {
            'name': 'Dr. Pramod Joshi',
            'specialization': 'preventive_cardiology',
            'hospital': 'Kathmandu Medical College',
            'address': 'Sinamangal, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.6937,
            'longitude': 85.3531,
            'phone': '+977-1-4217766',
            'email': 'pramod.joshi@kmc.edu.np',
            'years_experience': 13,
            'consultation_fee': 1600.0,
            'available_days': json.dumps(['Monday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']),
            'rating': 4.4,
            'total_reviews': 71
        },
        {
            'name': 'Dr. Laxmi Gurung',
            'specialization': 'cardiology',
            'hospital': 'Manmohan Cardiothoracic Vascular and Transplant Center',
            'address': 'Maharajgunj, Kathmandu',
            'city': 'Kathmandu',
            'state': 'Bagmati Province',
            'latitude': 27.7394,
            'longitude': 85.3390,
            'phone': '+977-1-4371374',
            'email': 'laxmi.gurung@manmohan.org.np',
            'years_experience': 17,
            'consultation_fee': 2400.0,
            'available_days': json.dumps(['Tuesday', 'Wednesday', 'Friday', 'Saturday']),
            'rating': 4.8,
            'total_reviews': 134
        }
    ]
    
    return doctors_data

def create_sample_reviews_data():
    """Create sample review data for doctors"""
    
    reviews_data = [
        # Reviews for Dr. Rajesh Sharma (doctor_id: 1)
        {
            'doctor_id': 1,
            'patient_name': 'Anonymous Patient',
            'rating': 5,
            'punctuality_rating': 5,
            'knowledge_rating': 5,
            'helpfulness_rating': 4,
            'review_text': 'Excellent doctor with great expertise in interventional cardiology. Very thorough examination and explained everything clearly.'
        },
        {
            'doctor_id': 1,
            'patient_name': 'Anonymous Patient',
            'rating': 4,
            'punctuality_rating': 4,
            'knowledge_rating': 5,
            'helpfulness_rating': 5,
            'review_text': 'Great experience. Doctor was very patient and answered all my questions.'
        },
        
        # Reviews for Dr. Sunita Poudel (doctor_id: 2)
        {
            'doctor_id': 2,
            'patient_name': 'Anonymous Patient',
            'rating': 5,
            'punctuality_rating': 4,
            'knowledge_rating': 5,
            'helpfulness_rating': 5,
            'review_text': 'Dr. Poudel is very knowledgeable and caring. Took time to explain my condition.'
        },
        
        # Reviews for Dr. Amrit Karki (doctor_id: 3)
        {
            'doctor_id': 3,
            'patient_name': 'Anonymous Patient',
            'rating': 5,
            'punctuality_rating': 5,
            'knowledge_rating': 5,
            'helpfulness_rating': 5,
            'review_text': 'Outstanding specialist in electrophysiology. Very professional and skilled.'
        },
        
        # Reviews for Dr. Maya Thapa (doctor_id: 4)
        {
            'doctor_id': 4,
            'patient_name': 'Anonymous Patient',
            'rating': 4,
            'punctuality_rating': 4,
            'knowledge_rating': 4,
            'helpfulness_rating': 5,
            'review_text': 'Good preventive care approach. Doctor emphasizes lifestyle changes.'
        },
        
        # Reviews for Dr. Bikash Shrestha (doctor_id: 5)
        {
            'doctor_id': 5,
            'patient_name': 'Anonymous Patient',
            'rating': 5,
            'punctuality_rating': 5,
            'knowledge_rating': 4,
            'helpfulness_rating': 5,
            'review_text': 'Very punctual and professional. Good diagnostic skills.'
        }
    ]
    
    return reviews_data

def populate_sample_data():
    """Populate database with sample doctors and reviews"""
    
    # Create tables if they don't exist
    create_tables()
    
    # Get database session
    session = get_db_session()
    
    try:
        # Check if data already exists
        existing_doctors = session.query(Doctor).count()
        if existing_doctors > 0:
            print(f"Database already contains {existing_doctors} doctors. Skipping population.")
            return
        
        # Add sample doctors
        doctors_data = create_sample_doctors_data()
        print(f"Adding {len(doctors_data)} sample doctors...")
        
        for doctor_data in doctors_data:
            doctor = Doctor(**doctor_data)
            session.add(doctor)
        
        session.commit()
        print("Sample doctors added successfully!")
        
        # Add sample reviews
        reviews_data = create_sample_reviews_data()
        print(f"Adding {len(reviews_data)} sample reviews...")
        
        for review_data in reviews_data:
            review = DoctorReview(**review_data)
            session.add(review)
        
        session.commit()
        print("Sample reviews added successfully!")
        
        # Verify data
        total_doctors = session.query(Doctor).count()
        total_reviews = session.query(DoctorReview).count()
        
        print(f"\nDatabase populated successfully!")
        print(f"Total doctors: {total_doctors}")
        print(f"Total reviews: {total_reviews}")
        
        # Display sample doctors
        print("\nSample of added doctors:")
        doctors = session.query(Doctor).limit(3).all()
        for doctor in doctors:
            print(f"- {doctor.name} ({doctor.specialization}) at {doctor.hospital}")
            
    except Exception as e:
        session.rollback()
        print(f"Error populating database: {e}")
        
    finally:
        session.close()

if __name__ == "__main__":
    populate_sample_data()
