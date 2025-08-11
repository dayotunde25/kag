import os
from flask import render_template, request, redirect, url_for, flash, session, current_app, jsonify
from werkzeug.utils import secure_filename
from app.admin import admin_bp
from app.models import AdminUser, Property, PropertyImage, Testimonial, BlogPost, Booking, Inquiry
from app import db


def admin_required(f):
    """Decorator to require admin authentication"""
    def decorated_function(*args, **kwargs):
        if 'admin_user_id' not in session:
            return redirect(url_for('admin.login'))
        
        user = AdminUser.query.get(session['admin_user_id'])
        if not user or not user.active:
            session.pop('admin_user_id', None)
            return redirect(url_for('admin.login'))
        
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function


@admin_bp.route('/')
@admin_required
def dashboard():
    """Admin dashboard"""
    # Get statistics
    stats = {
        'total_properties': Property.query.count(),
        'published_properties': Property.query.filter_by(published=True).count(),
        'total_inquiries': Inquiry.query.count(),
        'total_bookings': Booking.query.count(),
        'total_testimonials': Testimonial.query.count(),
        'total_blog_posts': BlogPost.query.count()
    }
    
    # Get recent inquiries
    recent_inquiries = Inquiry.query.order_by(Inquiry.created_at.desc()).limit(5).all()
    
    # Get recent bookings
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_inquiries=recent_inquiries,
                         recent_bookings=recent_bookings)


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('admin/login.html')
        
        user = AdminUser.query.filter_by(email=email).first()
        
        if user and user.check_password(password) and user.active:
            session['admin_user_id'] = user.id
            from datetime import datetime
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            flash('Login successful', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('admin/login.html')


@admin_bp.route('/logout')
def logout():
    """Admin logout"""
    session.pop('admin_user_id', None)
    flash('You have been logged out', 'info')
    return redirect(url_for('admin.login'))


@admin_bp.route('/properties')
@admin_required
def properties():
    """List all properties"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    properties = Property.query.order_by(Property.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('admin/properties/list.html', properties=properties)


@admin_bp.route('/properties/new', methods=['GET', 'POST'])
@admin_required
def new_property():
    """Create new property"""
    if request.method == 'POST':
        try:
            from app.models import PropertyType, PropertyStatus
            
            # Create property
            property_obj = Property(
                title=request.form.get('title'),
                slug=request.form.get('slug'),
                property_code=request.form.get('property_code'),
                description=request.form.get('description'),
                price=float(request.form.get('price', 0)),
                property_type=PropertyType(request.form.get('property_type')),
                status=PropertyStatus(request.form.get('status')),
                land_size=request.form.get('land_size'),
                bedrooms=int(request.form.get('bedrooms', 0)) if request.form.get('bedrooms') else None,
                bathrooms=int(request.form.get('bathrooms', 0)) if request.form.get('bathrooms') else None,
                parking_spaces=int(request.form.get('parking_spaces', 0)) if request.form.get('parking_spaces') else None,
                address_line1=request.form.get('address_line1'),
                address_line2=request.form.get('address_line2'),
                city=request.form.get('city'),
                state=request.form.get('state'),
                latitude=float(request.form.get('latitude')) if request.form.get('latitude') else None,
                longitude=float(request.form.get('longitude')) if request.form.get('longitude') else None,
                published=bool(request.form.get('published'))
            )
            
            # Handle features
            features = request.form.getlist('features')
            if features:
                property_obj.features = features
            
            db.session.add(property_obj)
            db.session.commit()
            
            flash('Property created successfully', 'success')
            return redirect(url_for('admin.properties'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating property: {str(e)}', 'error')
    
    return render_template('admin/properties/form.html', property=None)


@admin_bp.route('/properties/<property_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_property(property_id):
    """Edit property"""
    property_obj = Property.query.get_or_404(property_id)
    
    if request.method == 'POST':
        try:
            from app.models import PropertyType, PropertyStatus
            
            # Update property
            property_obj.title = request.form.get('title')
            property_obj.slug = request.form.get('slug')
            property_obj.property_code = request.form.get('property_code')
            property_obj.description = request.form.get('description')
            property_obj.price = float(request.form.get('price', 0))
            property_obj.property_type = PropertyType(request.form.get('property_type'))
            property_obj.status = PropertyStatus(request.form.get('status'))
            property_obj.land_size = request.form.get('land_size')
            property_obj.bedrooms = int(request.form.get('bedrooms', 0)) if request.form.get('bedrooms') else None
            property_obj.bathrooms = int(request.form.get('bathrooms', 0)) if request.form.get('bathrooms') else None
            property_obj.parking_spaces = int(request.form.get('parking_spaces', 0)) if request.form.get('parking_spaces') else None
            property_obj.address_line1 = request.form.get('address_line1')
            property_obj.address_line2 = request.form.get('address_line2')
            property_obj.city = request.form.get('city')
            property_obj.state = request.form.get('state')
            property_obj.latitude = float(request.form.get('latitude')) if request.form.get('latitude') else None
            property_obj.longitude = float(request.form.get('longitude')) if request.form.get('longitude') else None
            property_obj.published = bool(request.form.get('published'))
            
            # Handle features
            features = request.form.getlist('features')
            property_obj.features = features if features else None
            
            db.session.commit()
            
            flash('Property updated successfully', 'success')
            return redirect(url_for('admin.properties'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating property: {str(e)}', 'error')
    
    return render_template('admin/properties/form.html', property=property_obj)


@admin_bp.route('/properties/<property_id>/delete', methods=['POST'])
@admin_required
def delete_property(property_id):
    """Delete property"""
    property_obj = Property.query.get_or_404(property_id)
    
    try:
        db.session.delete(property_obj)
        db.session.commit()
        flash('Property deleted successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting property: {str(e)}', 'error')
    
    return redirect(url_for('admin.properties'))


@admin_bp.route('/properties/<property_id>/images')
@admin_required
def property_images(property_id):
    """Manage property images"""
    property_obj = Property.query.get_or_404(property_id)
    return render_template('admin/properties/images.html', property=property_obj)


@admin_bp.route('/upload-image', methods=['POST'])
@admin_required
def upload_image():
    """Upload property image"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    property_id = request.form.get('property_id')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not property_id:
        return jsonify({'error': 'Property ID required'}), 400
    
    property_obj = Property.query.get(property_id)
    if not property_obj:
        return jsonify({'error': 'Property not found'}), 404
    
    if file and allowed_file(file.filename):
        try:
            filename = secure_filename(file.filename)
            # Add timestamp to avoid conflicts
            import time
            filename = f"{int(time.time())}_{filename}"
            
            # Create upload directory if it doesn't exist
            upload_dir = os.path.join(current_app.instance_path, 'static', 'uploads', 'properties')
            os.makedirs(upload_dir, exist_ok=True)
            
            file_path = os.path.join(upload_dir, filename)
            file.save(file_path)
            
            # Save to database
            image = PropertyImage(
                property_id=property_id,
                file_path=f"uploads/properties/{filename}",
                alt_text=request.form.get('alt_text', ''),
                order=len(property_obj.images)
            )
            
            db.session.add(image)
            db.session.commit()
            
            return jsonify({
                'message': 'Image uploaded successfully',
                'image': image.to_dict()
            }), 201
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': f'Upload failed: {str(e)}'}), 500
    
    return jsonify({'error': 'Invalid file type'}), 400


def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif,pdf').split(',')
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions
