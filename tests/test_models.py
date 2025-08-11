import pytest
from decimal import Decimal
from app.models import Property, PropertyImage, AdminUser, Testimonial, BlogPost, Booking, Inquiry
from app.models import PropertyType, PropertyStatus, BookingStatus
from app import db


class TestAdminUser:
    """Test AdminUser model"""
    
    def test_create_admin_user(self, app):
        """Test creating an admin user"""
        with app.app_context():
            user = AdminUser(
                email='test@example.com',
                name='Test User',
                role='admin'
            )
            user.set_password('testpass123')
            
            db.session.add(user)
            db.session.commit()
            
            assert user.id is not None
            assert user.email == 'test@example.com'
            assert user.name == 'Test User'
            assert user.role == 'admin'
            assert user.active is True
            assert user.check_password('testpass123') is True
            assert user.check_password('wrongpass') is False
    
    def test_admin_user_to_dict(self, app, admin_user):
        """Test AdminUser to_dict method"""
        with app.app_context():
            user_dict = admin_user.to_dict()
            
            assert 'id' in user_dict
            assert user_dict['email'] == 'admin@test.com'
            assert user_dict['name'] == 'Test Admin'
            assert user_dict['role'] == 'admin'
            assert user_dict['active'] is True
            assert 'password_hash' not in user_dict


class TestProperty:
    """Test Property model"""
    
    def test_create_property(self, app):
        """Test creating a property"""
        with app.app_context():
            property_obj = Property(
                title='Test Property',
                slug='test-property',
                property_code='TEST-001',
                description='A test property',
                price=Decimal('1000000'),
                property_type=PropertyType.HOUSE,
                status=PropertyStatus.FOR_SALE,
                bedrooms=3,
                bathrooms=2,
                city='Lagos',
                state='Lagos'
            )
            
            db.session.add(property_obj)
            db.session.commit()
            
            assert property_obj.id is not None
            assert property_obj.title == 'Test Property'
            assert property_obj.slug == 'test-property'
            assert property_obj.property_code == 'TEST-001'
            assert property_obj.price == Decimal('1000000')
            assert property_obj.property_type == PropertyType.HOUSE
            assert property_obj.status == PropertyStatus.FOR_SALE
            assert property_obj.bedrooms == 3
            assert property_obj.bathrooms == 2
            assert property_obj.published is False  # Default value
    
    def test_property_to_dict(self, app, sample_property):
        """Test Property to_dict method"""
        with app.app_context():
            property_dict = sample_property.to_dict()
            
            assert 'id' in property_dict
            assert property_dict['title'] == 'Test Property'
            assert property_dict['slug'] == 'test-property'
            assert property_dict['property_code'] == 'TEST-001'
            assert property_dict['price'] == 1000000.0
            assert property_dict['property_type'] == 'HOUSE'
            assert property_dict['status'] == 'FOR_SALE'
            assert property_dict['bedrooms'] == 3
            assert property_dict['bathrooms'] == 2
            assert property_dict['city'] == 'Lagos'
            assert property_dict['state'] == 'Lagos'
            assert 'images' in property_dict
            assert isinstance(property_dict['images'], list)
    
    def test_property_with_images(self, app, sample_property):
        """Test property with images relationship"""
        with app.app_context():
            # Add an image to the property
            image = PropertyImage(
                property_id=sample_property.id,
                file_path='test/image.jpg',
                alt_text='Test image',
                order=0
            )
            db.session.add(image)
            db.session.commit()
            
            # Refresh the property to get the relationship
            db.session.refresh(sample_property)
            
            assert len(sample_property.images) == 1
            assert sample_property.images[0].file_path == 'test/image.jpg'
            assert sample_property.images[0].alt_text == 'Test image'
            
            # Test to_dict includes images
            property_dict = sample_property.to_dict()
            assert len(property_dict['images']) == 1
            assert property_dict['images'][0]['file_path'] == 'test/image.jpg'


class TestTestimonial:
    """Test Testimonial model"""
    
    def test_create_testimonial(self, app):
        """Test creating a testimonial"""
        with app.app_context():
            testimonial = Testimonial(
                name='John Doe',
                role='Customer',
                content='Great service!',
                published=True
            )
            
            db.session.add(testimonial)
            db.session.commit()
            
            assert testimonial.id is not None
            assert testimonial.name == 'John Doe'
            assert testimonial.role == 'Customer'
            assert testimonial.content == 'Great service!'
            assert testimonial.published is True
    
    def test_testimonial_to_dict(self, app):
        """Test Testimonial to_dict method"""
        with app.app_context():
            testimonial = Testimonial(
                name='Jane Smith',
                role='Client',
                content='Excellent experience!',
                published=True
            )
            
            db.session.add(testimonial)
            db.session.commit()
            
            testimonial_dict = testimonial.to_dict()
            
            assert 'id' in testimonial_dict
            assert testimonial_dict['name'] == 'Jane Smith'
            assert testimonial_dict['role'] == 'Client'
            assert testimonial_dict['content'] == 'Excellent experience!'
            assert testimonial_dict['published'] is True


class TestBlogPost:
    """Test BlogPost model"""
    
    def test_create_blog_post(self, app):
        """Test creating a blog post"""
        with app.app_context():
            post = BlogPost(
                title='Test Blog Post',
                slug='test-blog-post',
                body='This is a test blog post content.',
                author='Test Author',
                tags=['test', 'blog'],
                published=True
            )
            
            db.session.add(post)
            db.session.commit()
            
            assert post.id is not None
            assert post.title == 'Test Blog Post'
            assert post.slug == 'test-blog-post'
            assert post.body == 'This is a test blog post content.'
            assert post.author == 'Test Author'
            assert post.tags == ['test', 'blog']
            assert post.published is True
    
    def test_blog_post_to_dict(self, app):
        """Test BlogPost to_dict method"""
        with app.app_context():
            post = BlogPost(
                title='Another Test Post',
                slug='another-test-post',
                excerpt='Test excerpt',
                body='Test body content',
                author='Author Name',
                published=False
            )
            
            db.session.add(post)
            db.session.commit()
            
            post_dict = post.to_dict()
            
            assert 'id' in post_dict
            assert post_dict['title'] == 'Another Test Post'
            assert post_dict['slug'] == 'another-test-post'
            assert post_dict['excerpt'] == 'Test excerpt'
            assert post_dict['body'] == 'Test body content'
            assert post_dict['author'] == 'Author Name'
            assert post_dict['published'] is False


class TestBooking:
    """Test Booking model"""
    
    def test_create_booking(self, app, sample_property):
        """Test creating a booking"""
        with app.app_context():
            booking = Booking(
                property_id=sample_property.id,
                name='John Customer',
                email='john@example.com',
                phone='+2348012345678',
                amount=Decimal('50000'),
                reference='TEST-REF-001',
                status=BookingStatus.PENDING
            )
            
            db.session.add(booking)
            db.session.commit()
            
            assert booking.id is not None
            assert booking.property_id == sample_property.id
            assert booking.name == 'John Customer'
            assert booking.email == 'john@example.com'
            assert booking.phone == '+2348012345678'
            assert booking.amount == Decimal('50000')
            assert booking.reference == 'TEST-REF-001'
            assert booking.status == BookingStatus.PENDING
    
    def test_booking_to_dict(self, app, sample_property):
        """Test Booking to_dict method"""
        with app.app_context():
            booking = Booking(
                property_id=sample_property.id,
                name='Jane Customer',
                email='jane@example.com',
                phone='+2348087654321',
                amount=Decimal('75000'),
                reference='TEST-REF-002',
                status=BookingStatus.CONFIRMED
            )
            
            db.session.add(booking)
            db.session.commit()
            
            booking_dict = booking.to_dict()
            
            assert 'id' in booking_dict
            assert booking_dict['property_id'] == sample_property.id
            assert booking_dict['name'] == 'Jane Customer'
            assert booking_dict['email'] == 'jane@example.com'
            assert booking_dict['phone'] == '+2348087654321'
            assert booking_dict['amount'] == 75000.0
            assert booking_dict['reference'] == 'TEST-REF-002'
            assert booking_dict['status'] == 'CONFIRMED'


class TestInquiry:
    """Test Inquiry model"""
    
    def test_create_inquiry(self, app, sample_property):
        """Test creating an inquiry"""
        with app.app_context():
            inquiry = Inquiry(
                property_id=sample_property.id,
                name='Interested Buyer',
                email='buyer@example.com',
                phone='+2348011111111',
                message='I am interested in this property. Please contact me.'
            )
            
            db.session.add(inquiry)
            db.session.commit()
            
            assert inquiry.id is not None
            assert inquiry.property_id == sample_property.id
            assert inquiry.name == 'Interested Buyer'
            assert inquiry.email == 'buyer@example.com'
            assert inquiry.phone == '+2348011111111'
            assert inquiry.message == 'I am interested in this property. Please contact me.'
    
    def test_inquiry_to_dict(self, app, sample_property):
        """Test Inquiry to_dict method"""
        with app.app_context():
            inquiry = Inquiry(
                property_id=sample_property.id,
                name='Another Buyer',
                email='another@example.com',
                message='What is the final price?'
            )
            
            db.session.add(inquiry)
            db.session.commit()
            
            inquiry_dict = inquiry.to_dict()
            
            assert 'id' in inquiry_dict
            assert inquiry_dict['property_id'] == sample_property.id
            assert inquiry_dict['name'] == 'Another Buyer'
            assert inquiry_dict['email'] == 'another@example.com'
            assert inquiry_dict['message'] == 'What is the final price?'
