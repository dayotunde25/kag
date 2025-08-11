import pytest
import tempfile
import os
from app import create_app, db
from app.models import AdminUser, Property, PropertyType, PropertyStatus


@pytest.fixture
def app():
    """Create application for testing"""
    # Create a temporary file for the test database
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'WTF_CSRF_ENABLED': False,
        'SECRET_KEY': 'test-secret-key',
        'JWT_SECRET_KEY': 'test-jwt-secret',
        'PAYMENT_ENABLED': False,
        'EMAIL_BACKEND': 'console'
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create test CLI runner"""
    return app.test_cli_runner()


@pytest.fixture
def admin_user(app):
    """Create admin user for testing"""
    with app.app_context():
        admin = AdminUser(
            email='admin@test.com',
            name='Test Admin',
            role='admin',
            active=True
        )
        admin.set_password('testpass123')
        db.session.add(admin)
        db.session.commit()
        return admin


@pytest.fixture
def auth_headers(client, admin_user):
    """Get authentication headers for API requests"""
    response = client.post('/api/auth/login', json={
        'email': 'admin@test.com',
        'password': 'testpass123'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    token = data['access_token']
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def sample_property(app, admin_user):
    """Create a sample property for testing"""
    with app.app_context():
        property_obj = Property(
            title='Test Property',
            slug='test-property',
            property_code='TEST-001',
            description='A test property for unit testing',
            price=1000000,
            property_type=PropertyType.HOUSE,
            status=PropertyStatus.FOR_SALE,
            bedrooms=3,
            bathrooms=2,
            city='Lagos',
            state='Lagos',
            published=True
        )
        db.session.add(property_obj)
        db.session.commit()
        return property_obj


@pytest.fixture
def sample_properties(app, admin_user):
    """Create multiple sample properties for testing"""
    with app.app_context():
        properties = []
        for i in range(5):
            property_obj = Property(
                title=f'Test Property {i+1}',
                slug=f'test-property-{i+1}',
                property_code=f'TEST-{i+1:03d}',
                description=f'Test property {i+1} for unit testing',
                price=1000000 * (i+1),
                property_type=PropertyType.HOUSE,
                status=PropertyStatus.FOR_SALE,
                bedrooms=2 + i,
                bathrooms=1 + i,
                city='Lagos' if i % 2 == 0 else 'Abuja',
                state='Lagos' if i % 2 == 0 else 'FCT',
                published=True
            )
            db.session.add(property_obj)
            properties.append(property_obj)
        
        db.session.commit()
        return properties
