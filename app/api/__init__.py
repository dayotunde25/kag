from flask import Blueprint

api_bp = Blueprint('api', __name__)

from app.api import properties, auth, bookings, testimonials, blog, inquiries
