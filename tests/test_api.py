import pytest
import json
from app.models import Property, Testimonial, BlogPost, Booking, Inquiry
from app.models import PropertyType, PropertyStatus
from app import db


class TestAuthAPI:
    """Test authentication API endpoints"""
    
    def test_login_success(self, client, admin_user):
        """Test successful login"""
        response = client.post('/api/auth/login', json={
            'email': 'admin@test.com',
            'password': 'testpass123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
        assert 'user' in data
        assert data['user']['email'] == 'admin@test.com'
        assert data['user']['name'] == 'Test Admin'
    
    def test_login_invalid_credentials(self, client, admin_user):
        """Test login with invalid credentials"""
        response = client.post('/api/auth/login', json={
            'email': 'admin@test.com',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
    
    def test_login_missing_data(self, client):
        """Test login with missing data"""
        response = client.post('/api/auth/login', json={
            'email': 'admin@test.com'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = client.get('/api/auth/me', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['email'] == 'admin@test.com'
        assert data['name'] == 'Test Admin'
        assert data['role'] == 'admin'
    
    def test_get_current_user_unauthorized(self, client):
        """Test getting current user without authentication"""
        response = client.get('/api/auth/me')
        
        assert response.status_code == 401


class TestPropertiesAPI:
    """Test properties API endpoints"""
    
    def test_list_properties_empty(self, client):
        """Test listing properties when none exist"""
        response = client.get('/api/properties/')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'properties' in data
        assert 'pagination' in data
        assert len(data['properties']) == 0
        assert data['pagination']['total'] == 0
    
    def test_list_properties_with_data(self, client, sample_properties):
        """Test listing properties with data"""
        response = client.get('/api/properties/')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['properties']) == 5
        assert data['pagination']['total'] == 5
        
        # Check first property
        first_property = data['properties'][0]
        assert 'id' in first_property
        assert 'title' in first_property
        assert 'slug' in first_property
        assert 'price' in first_property
        assert 'property_type' in first_property
        assert 'status' in first_property
    
    def test_list_properties_with_filters(self, client, sample_properties):
        """Test listing properties with filters"""
        # Filter by city
        response = client.get('/api/properties/?city=Lagos')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['properties']) == 3  # 3 properties in Lagos
        
        # Filter by property type
        response = client.get('/api/properties/?type=HOUSE')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['properties']) == 5  # All test properties are houses
        
        # Filter by price range
        response = client.get('/api/properties/?max_price=2000000')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['properties']) == 2  # Properties under 2M
    
    def test_get_property_by_slug(self, client, sample_property):
        """Test getting property by slug"""
        response = client.get('/api/properties/test-property')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['title'] == 'Test Property'
        assert data['slug'] == 'test-property'
        assert data['property_code'] == 'TEST-001'
        assert data['price'] == 1000000.0
    
    def test_get_property_not_found(self, client):
        """Test getting non-existent property"""
        response = client.get('/api/properties/non-existent-property')
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
    
    def test_create_property_success(self, client, auth_headers):
        """Test creating a property successfully"""
        property_data = {
            'title': 'New Test Property',
            'slug': 'new-test-property',
            'property_code': 'NEW-001',
            'description': 'A new test property',
            'price': 2000000,
            'property_type': 'HOUSE',
            'status': 'FOR_SALE',
            'bedrooms': 4,
            'bathrooms': 3,
            'city': 'Abuja',
            'state': 'FCT',
            'published': True
        }
        
        response = client.post('/api/properties/', 
                             json=property_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['title'] == 'New Test Property'
        assert data['slug'] == 'new-test-property'
        assert data['property_code'] == 'NEW-001'
        assert data['price'] == 2000000.0
        assert data['published'] is True
    
    def test_create_property_unauthorized(self, client):
        """Test creating property without authentication"""
        property_data = {
            'title': 'Unauthorized Property',
            'slug': 'unauthorized-property',
            'property_code': 'UNAUTH-001',
            'price': 1000000,
            'property_type': 'HOUSE',
            'status': 'FOR_SALE'
        }
        
        response = client.post('/api/properties/', json=property_data)
        
        assert response.status_code == 401
    
    def test_create_property_missing_required_fields(self, client, auth_headers):
        """Test creating property with missing required fields"""
        property_data = {
            'title': 'Incomplete Property'
            # Missing required fields
        }
        
        response = client.post('/api/properties/', 
                             json=property_data, 
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_create_property_duplicate_slug(self, client, auth_headers, sample_property):
        """Test creating property with duplicate slug"""
        property_data = {
            'title': 'Duplicate Slug Property',
            'slug': 'test-property',  # Same as sample_property
            'property_code': 'DUP-001',
            'price': 1000000,
            'property_type': 'HOUSE',
            'status': 'FOR_SALE'
        }
        
        response = client.post('/api/properties/', 
                             json=property_data, 
                             headers=auth_headers)
        
        assert response.status_code == 409
        data = response.get_json()
        assert 'error' in data
        assert 'already exists' in data['error']


class TestInquiriesAPI:
    """Test inquiries API endpoints"""
    
    def test_submit_inquiry_success(self, client, sample_property):
        """Test submitting an inquiry successfully"""
        inquiry_data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'phone': '+2348012345678',
            'message': 'I am interested in this property.'
        }
        
        response = client.post('/api/properties/test-property/inquiry', 
                             json=inquiry_data)
        
        assert response.status_code == 201
        data = response.get_json()
        assert 'message' in data
        assert 'inquiry_id' in data
        assert 'successfully' in data['message']
    
    def test_submit_inquiry_missing_fields(self, client, sample_property):
        """Test submitting inquiry with missing required fields"""
        inquiry_data = {
            'name': 'John Doe'
            # Missing email and message
        }
        
        response = client.post('/api/properties/test-property/inquiry', 
                             json=inquiry_data)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
    
    def test_submit_inquiry_invalid_email(self, client, sample_property):
        """Test submitting inquiry with invalid email"""
        inquiry_data = {
            'name': 'John Doe',
            'email': 'invalid-email',
            'message': 'I am interested in this property.'
        }
        
        response = client.post('/api/properties/test-property/inquiry', 
                             json=inquiry_data)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data
        assert 'email' in data['error'].lower()
    
    def test_submit_inquiry_property_not_found(self, client):
        """Test submitting inquiry for non-existent property"""
        inquiry_data = {
            'name': 'John Doe',
            'email': 'john@example.com',
            'message': 'I am interested in this property.'
        }
        
        response = client.post('/api/properties/non-existent/inquiry', 
                             json=inquiry_data)
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
    
    def test_list_inquiries_success(self, client, auth_headers, sample_property):
        """Test listing inquiries as admin"""
        # First create an inquiry
        with client.application.app_context():
            inquiry = Inquiry(
                property_id=sample_property.id,
                name='Test Inquirer',
                email='inquirer@example.com',
                message='Test inquiry message'
            )
            db.session.add(inquiry)
            db.session.commit()
        
        response = client.get('/api/inquiries/', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'inquiries' in data
        assert 'pagination' in data
        assert len(data['inquiries']) >= 1
    
    def test_list_inquiries_unauthorized(self, client):
        """Test listing inquiries without authentication"""
        response = client.get('/api/inquiries/')
        
        assert response.status_code == 401


class TestTestimonialsAPI:
    """Test testimonials API endpoints"""
    
    def test_list_testimonials(self, client):
        """Test listing published testimonials"""
        # Create test testimonials
        with client.application.app_context():
            testimonial1 = Testimonial(
                name='Happy Customer 1',
                content='Great service!',
                published=True
            )
            testimonial2 = Testimonial(
                name='Happy Customer 2',
                content='Excellent experience!',
                published=False  # Not published
            )
            db.session.add_all([testimonial1, testimonial2])
            db.session.commit()
        
        response = client.get('/api/testimonials/')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'testimonials' in data
        assert len(data['testimonials']) == 1  # Only published testimonial
        assert data['testimonials'][0]['name'] == 'Happy Customer 1'
    
    def test_create_testimonial_success(self, client, auth_headers):
        """Test creating a testimonial successfully"""
        testimonial_data = {
            'name': 'New Customer',
            'role': 'Property Buyer',
            'content': 'Amazing service and support!',
            'published': True
        }
        
        response = client.post('/api/testimonials/', 
                             json=testimonial_data, 
                             headers=auth_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['name'] == 'New Customer'
        assert data['role'] == 'Property Buyer'
        assert data['content'] == 'Amazing service and support!'
        assert data['published'] is True
    
    def test_create_testimonial_unauthorized(self, client):
        """Test creating testimonial without authentication"""
        testimonial_data = {
            'name': 'Unauthorized Customer',
            'content': 'This should not work'
        }
        
        response = client.post('/api/testimonials/', json=testimonial_data)
        
        assert response.status_code == 401
