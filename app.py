#!/usr/bin/env python3
"""
KAG Homes Nigeria - Real Estate Website
Main application entry point
"""

import os
from app import create_app, db
from app.models import Property, PropertyImage, Testimonial, BlogPost, Booking, AdminUser, Inquiry

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'Property': Property,
        'PropertyImage': PropertyImage,
        'Testimonial': Testimonial,
        'BlogPost': BlogPost,
        'Booking': Booking,
        'AdminUser': AdminUser,
        'Inquiry': Inquiry
    }

@app.cli.command()
def init_db():
    """Initialize the database."""
    db.create_all()
    print("Database initialized!")

@app.cli.command()
def seed_data():
    """Seed the database with sample data."""
    from scripts.seed_demo_data import seed_database
    seed_database()
    print("Database seeded with demo data!")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
