#!/usr/bin/env python3
"""
Seed script for KAG Homes Nigeria
Creates demo data for development and testing
"""

import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal

# Add the parent directory to the path so we can import the app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    Property, PropertyImage, Testimonial, BlogPost, AdminUser, 
    PropertyType, PropertyStatus
)


def create_admin_user():
    """Create default admin user"""
    admin_email = os.getenv('ADMIN_EMAIL', 'admin@kaghomes.ng')
    admin_password = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    # Check if admin already exists
    existing_admin = AdminUser.query.filter_by(email=admin_email).first()
    if existing_admin:
        print(f"Admin user {admin_email} already exists")
        return existing_admin
    
    admin = AdminUser(
        email=admin_email,
        name='KAG Admin',
        role='admin',
        active=True
    )
    admin.set_password(admin_password)
    
    db.session.add(admin)
    db.session.commit()
    
    print(f"Created admin user: {admin_email} / {admin_password}")
    return admin


def create_properties():
    """Create sample properties"""
    properties_data = [
        {
            'title': 'Luxury 4-Bedroom Duplex in Lekki',
            'slug': 'luxury-4-bedroom-duplex-lekki',
            'property_code': 'KAG-001',
            'description': 'Beautiful 4-bedroom duplex with modern amenities in the heart of Lekki. Features include a spacious living room, fitted kitchen, en-suite bathrooms, and a private garden.',
            'price': Decimal('45000000'),
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_SALE,
            'bedrooms': 4,
            'bathrooms': 5,
            'parking_spaces': 2,
            'land_size': '600sqm',
            'features': ['Swimming Pool', 'Generator', 'Security', 'Fitted Kitchen', 'Garden'],
            'address_line1': '15 Admiralty Way',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4474'),
            'longitude': Decimal('3.4106'),
            'published': True
        },
        {
            'title': 'Prime Commercial Land in Victoria Island',
            'slug': 'prime-commercial-land-victoria-island',
            'property_code': 'KAG-002',
            'description': 'Strategically located commercial land perfect for office complex or retail development. Excellent access to major roads and business districts.',
            'price': Decimal('120000000'),
            'property_type': PropertyType.LAND,
            'status': PropertyStatus.FOR_SALE,
            'land_size': '2000sqm',
            'features': ['Corner Piece', 'C of O', 'Fenced', 'Gated'],
            'address_line1': 'Tiamiyu Savage Street',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4281'),
            'longitude': Decimal('3.4219'),
            'published': True
        },
        {
            'title': '3-Bedroom Apartment in Ikoyi',
            'slug': '3-bedroom-apartment-ikoyi',
            'property_code': 'KAG-003',
            'description': 'Elegant 3-bedroom apartment with stunning views of Lagos lagoon. Located in a serene and secure environment with 24/7 security.',
            'price': Decimal('35000000'),
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_SALE,
            'bedrooms': 3,
            'bathrooms': 4,
            'parking_spaces': 2,
            'features': ['Lagoon View', 'Elevator', 'Gym', 'Swimming Pool', '24/7 Security'],
            'address_line1': 'Banana Island Road',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4395'),
            'longitude': Decimal('3.4347'),
            'published': True
        },
        {
            'title': 'Modern Office Complex in Abuja',
            'slug': 'modern-office-complex-abuja',
            'property_code': 'KAG-004',
            'description': 'State-of-the-art office complex in the heart of Abuja. Perfect for corporate headquarters with modern facilities and ample parking.',
            'price': Decimal('200000000'),
            'property_type': PropertyType.COMMERCIAL,
            'status': PropertyStatus.FOR_SALE,
            'parking_spaces': 50,
            'land_size': '3000sqm',
            'features': ['Central AC', 'Elevator', 'Conference Rooms', 'Cafeteria', 'Backup Power'],
            'address_line1': 'Central Business District',
            'city': 'Abuja',
            'state': 'FCT',
            'latitude': Decimal('9.0579'),
            'longitude': Decimal('7.4951'),
            'published': True
        },
        {
            'title': '5-Bedroom Mansion in Banana Island',
            'slug': '5-bedroom-mansion-banana-island',
            'property_code': 'KAG-005',
            'description': 'Exquisite 5-bedroom mansion on prestigious Banana Island. Features include a private cinema, wine cellar, and panoramic lagoon views.',
            'price': Decimal('150000000'),
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_SALE,
            'bedrooms': 5,
            'bathrooms': 7,
            'parking_spaces': 4,
            'land_size': '1200sqm',
            'features': ['Private Cinema', 'Wine Cellar', 'Lagoon View', 'Private Jetty', 'Staff Quarters'],
            'address_line1': 'Banana Island',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4395'),
            'longitude': Decimal('3.4347'),
            'published': True
        },
        {
            'title': 'Affordable 2-Bedroom in Ajah',
            'slug': 'affordable-2-bedroom-ajah',
            'property_code': 'KAG-006',
            'description': 'Well-designed 2-bedroom apartment in a growing neighborhood. Perfect for young professionals and small families.',
            'price': Decimal('15000000'),
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_SALE,
            'bedrooms': 2,
            'bathrooms': 3,
            'parking_spaces': 1,
            'features': ['Fitted Kitchen', 'Tiled Floors', 'Security', 'Water Supply'],
            'address_line1': 'Sangotedo',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4698'),
            'longitude': Decimal('3.6205'),
            'published': True
        },
        {
            'title': 'Residential Land in Ibadan',
            'slug': 'residential-land-ibadan',
            'property_code': 'KAG-007',
            'description': 'Dry land in a developing area of Ibadan. Perfect for building your dream home with easy access to major roads.',
            'price': Decimal('8000000'),
            'property_type': PropertyType.LAND,
            'status': PropertyStatus.FOR_SALE,
            'land_size': '1000sqm',
            'features': ['Dry Land', 'Survey Plan', 'Deed of Assignment', 'Accessible Road'],
            'address_line1': 'Oluyole Extension',
            'city': 'Ibadan',
            'state': 'Oyo',
            'latitude': Decimal('7.3775'),
            'longitude': Decimal('3.9470'),
            'published': True
        },
        {
            'title': 'Luxury Penthouse in Victoria Island',
            'slug': 'luxury-penthouse-victoria-island',
            'property_code': 'KAG-008',
            'description': 'Spectacular penthouse with 360-degree views of Lagos. Features include a private rooftop terrace and premium finishes throughout.',
            'price': Decimal('80000000'),
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_SALE,
            'bedrooms': 4,
            'bathrooms': 5,
            'parking_spaces': 3,
            'features': ['Rooftop Terrace', '360 Views', 'Premium Finishes', 'Smart Home', 'Concierge'],
            'address_line1': 'Ahmadu Bello Way',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.4281'),
            'longitude': Decimal('3.4219'),
            'published': True
        },
        {
            'title': 'Shopping Mall in Port Harcourt',
            'slug': 'shopping-mall-port-harcourt',
            'property_code': 'KAG-009',
            'description': 'Fully operational shopping mall with multiple retail units and food court. Excellent investment opportunity with steady rental income.',
            'price': Decimal('300000000'),
            'property_type': PropertyType.COMMERCIAL,
            'status': PropertyStatus.FOR_SALE,
            'parking_spaces': 100,
            'land_size': '5000sqm',
            'features': ['Food Court', 'Multiple Retail Units', 'Escalators', 'Central AC', 'Security'],
            'address_line1': 'GRA Phase 2',
            'city': 'Port Harcourt',
            'state': 'Rivers',
            'latitude': Decimal('4.8156'),
            'longitude': Decimal('7.0498'),
            'published': True
        },
        {
            'title': 'Serviced Apartment for Rent in Ikeja',
            'slug': 'serviced-apartment-rent-ikeja',
            'property_code': 'KAG-010',
            'description': 'Fully furnished 1-bedroom serviced apartment with housekeeping and security services. Perfect for short-term stays.',
            'price': Decimal('500000'),  # Monthly rent
            'property_type': PropertyType.HOUSE,
            'status': PropertyStatus.FOR_RENT,
            'bedrooms': 1,
            'bathrooms': 1,
            'parking_spaces': 1,
            'features': ['Fully Furnished', 'Housekeeping', 'WiFi', 'DSTV', 'Generator'],
            'address_line1': 'Allen Avenue',
            'city': 'Lagos',
            'state': 'Lagos',
            'latitude': Decimal('6.6018'),
            'longitude': Decimal('3.3515'),
            'published': True
        }
    ]
    
    created_properties = []
    for prop_data in properties_data:
        # Check if property already exists
        existing = Property.query.filter_by(property_code=prop_data['property_code']).first()
        if existing:
            print(f"Property {prop_data['property_code']} already exists")
            created_properties.append(existing)
            continue
        
        property_obj = Property(**prop_data)
        db.session.add(property_obj)
        created_properties.append(property_obj)
    
    db.session.commit()
    print(f"Created {len([p for p in created_properties if p.property_code.startswith('KAG-')])} properties")
    return created_properties


def create_testimonials():
    """Create sample testimonials"""
    testimonials_data = [
        {
            'name': 'Adebayo Johnson',
            'role': 'Business Owner',
            'content': 'KAG Homes helped me find the perfect office space for my business. Their professionalism and attention to detail is outstanding. I highly recommend them!',
            'published': True
        },
        {
            'name': 'Fatima Abdullahi',
            'role': 'Software Engineer',
            'content': 'I was looking for my first home and KAG Homes made the process so smooth. They understood my budget and found me a beautiful apartment in Lekki.',
            'published': True
        },
        {
            'name': 'Chinedu Okafor',
            'role': 'Investor',
            'content': 'As a real estate investor, I have worked with many agencies. KAG Homes stands out for their market knowledge and honest advice. Great team!',
            'published': True
        },
        {
            'name': 'Sarah Williams',
            'role': 'Expatriate',
            'content': 'Moving to Nigeria from abroad was stressful, but KAG Homes made finding accommodation easy. They were patient and helped me understand the local market.',
            'published': True
        },
        {
            'name': 'Ibrahim Musa',
            'role': 'Doctor',
            'content': 'Excellent service! They helped me sell my property quickly and at a fair price. The entire process was transparent and professional.',
            'published': True
        }
    ]

    created_testimonials = []
    for test_data in testimonials_data:
        # Check if testimonial already exists
        existing = Testimonial.query.filter_by(name=test_data['name']).first()
        if existing:
            print(f"Testimonial from {test_data['name']} already exists")
            created_testimonials.append(existing)
            continue

        testimonial = Testimonial(**test_data)
        db.session.add(testimonial)
        created_testimonials.append(testimonial)

    db.session.commit()
    print(f"Created {len(created_testimonials)} testimonials")
    return created_testimonials


def create_blog_posts():
    """Create sample blog posts"""
    blog_posts_data = [
        {
            'title': 'Top 10 Areas to Buy Property in Lagos 2024',
            'slug': 'top-10-areas-buy-property-lagos-2024',
            'excerpt': 'Discover the most promising areas in Lagos for property investment in 2024. From emerging neighborhoods to established districts.',
            'body': '''Lagos continues to be Nigeria's commercial hub and a hotspot for real estate investment. As we move through 2024, certain areas stand out for their growth potential and investment returns.

**1. Lekki Phase 1 & 2**
The Lekki corridor remains one of the most sought-after areas for both residential and commercial properties. With ongoing infrastructure development and proximity to the new airport, property values continue to appreciate.

**2. Victoria Island**
As the business district of Lagos, Victoria Island offers excellent opportunities for commercial real estate investment. The area commands premium rents and has strong capital appreciation potential.

**3. Ikoyi**
Known for its upscale residential properties, Ikoyi attracts high-net-worth individuals and expatriates. The area offers luxury apartments and houses with excellent amenities.

**4. Ajah**
An emerging area with significant growth potential. Ajah offers more affordable entry points while benefiting from the Lekki development spillover.

**5. Ikeja GRA**
The government residential area in Ikeja remains popular for its central location and established infrastructure.

When investing in Lagos real estate, consider factors such as infrastructure development, accessibility, security, and future growth plans. Always conduct thorough due diligence and work with reputable real estate professionals.''',
            'author': 'KAG Homes Team',
            'tags': ['Lagos', 'Investment', 'Property Guide', '2024'],
            'published': True,
            'published_at': datetime.now() - timedelta(days=5)
        },
        {
            'title': 'Understanding Property Documentation in Nigeria',
            'slug': 'understanding-property-documentation-nigeria',
            'excerpt': 'A comprehensive guide to property documents in Nigeria. Learn about C of O, Survey Plans, and other essential documents.',
            'body': '''Property documentation is crucial when buying real estate in Nigeria. Understanding the various documents and their importance can save you from future legal issues.

**Certificate of Occupancy (C of O)**
The C of O is the most important document for any property transaction in Nigeria. It serves as evidence of your right to occupy and use the land.

**Survey Plan**
A survey plan shows the exact location, dimensions, and boundaries of your property. It's essential for avoiding boundary disputes.

**Deed of Assignment**
This document transfers ownership from the seller to the buyer. It must be properly executed and registered.

**Building Plan Approval**
Before constructing any building, you must obtain approval from the relevant authorities. This ensures compliance with building codes and regulations.

**Tax Clearance**
Ensure all property taxes are up to date. This includes ground rent and other applicable taxes.

**Due Diligence Tips:**
- Verify all documents with relevant government agencies
- Conduct a thorough search at the Land Registry
- Engage a qualified lawyer for legal advice
- Inspect the physical property and its boundaries

Always work with experienced professionals when dealing with property transactions in Nigeria.''',
            'author': 'Legal Team',
            'tags': ['Documentation', 'Legal', 'Property Law', 'Nigeria'],
            'published': True,
            'published_at': datetime.now() - timedelta(days=12)
        },
        {
            'title': 'Real Estate Investment Trends in Nigeria 2024',
            'slug': 'real-estate-investment-trends-nigeria-2024',
            'excerpt': 'Explore the latest trends shaping Nigeria\'s real estate market in 2024, from technology adoption to sustainable development.',
            'body': '''The Nigerian real estate market is evolving rapidly, driven by technology, changing demographics, and economic factors. Here are the key trends shaping the industry in 2024.

**1. Technology Integration**
PropTech is revolutionizing how properties are marketed, sold, and managed. Virtual tours, online transactions, and digital documentation are becoming standard.

**2. Sustainable Development**
Green building practices are gaining traction. Developers are incorporating solar power, rainwater harvesting, and energy-efficient designs.

**3. Affordable Housing Focus**
Government initiatives and private sector partnerships are addressing the housing deficit through affordable housing schemes.

**4. Mixed-Use Developments**
Integrated developments combining residential, commercial, and recreational facilities are becoming popular, especially in urban areas.

**5. Infrastructure Development**
Major infrastructure projects like the Lagos-Ibadan railway and new airports are driving property development in connected areas.

**Investment Opportunities:**
- Emerging suburbs with infrastructure development
- Commercial properties in business districts
- Affordable housing projects
- Mixed-use developments

The key to successful real estate investment in Nigeria is staying informed about market trends and working with knowledgeable professionals.''',
            'author': 'Market Research Team',
            'tags': ['Investment', 'Trends', 'Market Analysis', '2024'],
            'published': True,
            'published_at': datetime.now() - timedelta(days=20)
        }
    ]

    created_posts = []
    for post_data in blog_posts_data:
        # Check if blog post already exists
        existing = BlogPost.query.filter_by(slug=post_data['slug']).first()
        if existing:
            print(f"Blog post {post_data['slug']} already exists")
            created_posts.append(existing)
            continue

        post = BlogPost(**post_data)
        db.session.add(post)
        created_posts.append(post)

    db.session.commit()
    print(f"Created {len(created_posts)} blog posts")
    return created_posts


def seed_database():
    """Main function to seed the database"""
    print("Starting database seeding...")

    # Create tables if they don't exist
    db.create_all()

    # Create admin user
    admin = create_admin_user()

    # Create properties
    properties = create_properties()

    # Create testimonials
    testimonials = create_testimonials()

    # Create blog posts
    blog_posts = create_blog_posts()

    print("Database seeding completed!")
    print(f"Summary:")
    print(f"- Admin user: {admin.email}")
    print(f"- Properties: {len(properties)}")
    print(f"- Testimonials: {len(testimonials)}")
    print(f"- Blog posts: {len(blog_posts)}")


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        seed_database()
