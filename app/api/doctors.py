from flask import Blueprint, jsonify
from app.database import models
from app.database.connection import get_db_session

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/', methods=['GET'])
def get_doctors():
    session = get_db_session()
    try:
        doctors = session.query(models.Doctor).all()
        result = []
        for doc in doctors:
            result.append({
                'id': doc.id,
                'name': doc.name,
                'specialization': doc.specialization,
                'hospital': doc.hospital,
                'address': doc.address,
                'city': doc.city,
                'state': doc.state,
                'phone': doc.phone,
                'email': doc.email,
                'years_experience': doc.years_experience,
                'rating': doc.rating,
                'total_reviews': doc.total_reviews
            })
        return jsonify(result)
    finally:
        session.close()
