import uuid
import requests
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from app.api import api_bp
from app.models import Property, Booking, AdminUser, BookingStatus
from app import db, limiter


@api_bp.route('/bookings/', methods=['POST'])
@limiter.limit("3 per minute")
@swag_from({
    'tags': ['Bookings'],
    'summary': 'Create booking',
    'description': 'Create a new booking and initiate payment',
    'parameters': [{
        'name': 'body',
        'in': 'body',
        'required': True,
        'schema': {
            'type': 'object',
            'properties': {
                'property_id': {'type': 'string'},
                'name': {'type': 'string'},
                'email': {'type': 'string', 'format': 'email'},
                'phone': {'type': 'string'},
                'amount': {'type': 'number'}
            },
            'required': ['property_id', 'name', 'email', 'phone', 'amount']
        }
    }],
    'responses': {
        201: {
            'description': 'Booking created successfully',
            'schema': {
                'type': 'object',
                'properties': {
                    'booking_id': {'type': 'string'},
                    'reference': {'type': 'string'},
                    'payment_url': {'type': 'string'},
                    'message': {'type': 'string'}
                }
            }
        },
        400: {'description': 'Invalid input'},
        404: {'description': 'Property not found'},
        429: {'description': 'Rate limit exceeded'}
    }
})
def create_booking():
    """Create a new booking and initiate payment"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required_fields = ['property_id', 'name', 'email', 'phone', 'amount']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check if property exists and is available
    property_obj = Property.query.filter_by(id=data['property_id'], published=True).first()
    if not property_obj:
        return jsonify({'error': 'Property not found'}), 404
    
    # Validate email format
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, data['email']):
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Validate amount
    try:
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid amount'}), 400
    
    try:
        # Generate unique reference
        reference = f"KAG-{uuid.uuid4().hex[:8].upper()}"
        
        # Create booking
        booking = Booking(
            property_id=property_obj.id,
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            amount=amount,
            reference=reference,
            status=BookingStatus.PENDING
        )
        
        db.session.add(booking)
        db.session.commit()
        
        # Initialize payment if enabled
        payment_url = None
        if current_app.config.get('PAYMENT_ENABLED'):
            payment_url = initialize_payment(booking)
        
        response_data = {
            'booking_id': booking.id,
            'reference': booking.reference,
            'message': 'Booking created successfully'
        }
        
        if payment_url:
            response_data['payment_url'] = payment_url
        else:
            response_data['message'] += '. Payment is currently disabled.'
        
        return jsonify(response_data), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create booking: {e}")
        return jsonify({'error': 'Failed to create booking'}), 500


@api_bp.route('/bookings/<booking_id>/status', methods=['GET'])
@swag_from({
    'tags': ['Bookings'],
    'summary': 'Check booking status',
    'description': 'Check the payment status of a booking',
    'parameters': [
        {'name': 'booking_id', 'in': 'path', 'type': 'string', 'required': True}
    ],
    'responses': {
        200: {
            'description': 'Booking status',
            'schema': {
                'type': 'object',
                'properties': {
                    'booking_id': {'type': 'string'},
                    'reference': {'type': 'string'},
                    'status': {'type': 'string'},
                    'amount': {'type': 'number'},
                    'property': {
                        'type': 'object',
                        'properties': {
                            'title': {'type': 'string'},
                            'property_code': {'type': 'string'}
                        }
                    }
                }
            }
        },
        404: {'description': 'Booking not found'}
    }
})
def get_booking_status(booking_id):
    """Check booking status"""
    booking = Booking.query.get(booking_id)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    # Verify payment status with Paystack if enabled
    if current_app.config.get('PAYMENT_ENABLED') and booking.reference:
        verify_payment_status(booking)
    
    return jsonify({
        'booking_id': booking.id,
        'reference': booking.reference,
        'status': booking.status.value,
        'amount': float(booking.amount),
        'property': {
            'title': booking.property.title,
            'property_code': booking.property.property_code
        }
    }), 200


@api_bp.route('/bookings/', methods=['GET'])
@jwt_required()
@swag_from({
    'tags': ['Bookings'],
    'summary': 'List bookings',
    'description': 'Get a paginated list of bookings (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [
        {'name': 'page', 'in': 'query', 'type': 'integer', 'default': 1},
        {'name': 'per_page', 'in': 'query', 'type': 'integer', 'default': 20},
        {'name': 'status', 'in': 'query', 'type': 'string'},
        {'name': 'property_id', 'in': 'query', 'type': 'string'}
    ],
    'responses': {
        200: {
            'description': 'List of bookings',
            'schema': {
                'type': 'object',
                'properties': {
                    'bookings': {
                        'type': 'array',
                        'items': {'$ref': '#/definitions/Booking'}
                    },
                    'pagination': {
                        'type': 'object',
                        'properties': {
                            'page': {'type': 'integer'},
                            'per_page': {'type': 'integer'},
                            'total': {'type': 'integer'},
                            'pages': {'type': 'integer'}
                        }
                    }
                }
            }
        },
        401: {'description': 'Unauthorized'}
    }
})
def list_bookings():
    """List bookings (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    
    # Build query
    query = Booking.query
    
    # Apply filters
    if request.args.get('status'):
        try:
            status = BookingStatus(request.args.get('status'))
            query = query.filter_by(status=status)
        except ValueError:
            pass
    
    if request.args.get('property_id'):
        query = query.filter_by(property_id=request.args.get('property_id'))
    
    # Order by created_at desc
    query = query.order_by(Booking.created_at.desc())
    
    # Paginate
    pagination = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    bookings = []
    for booking in pagination.items:
        booking_data = booking.to_dict()
        # Add property information
        if booking.property:
            booking_data['property'] = {
                'title': booking.property.title,
                'slug': booking.property.slug,
                'property_code': booking.property.property_code
            }
        bookings.append(booking_data)
    
    return jsonify({
        'bookings': bookings,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


def initialize_payment(booking):
    """Initialize payment with Paystack"""
    try:
        paystack_secret = current_app.config.get('PAYSTACK_SECRET_KEY')
        if not paystack_secret:
            current_app.logger.error("Paystack secret key not configured")
            return None
        
        url = "https://api.paystack.co/transaction/initialize"
        headers = {
            "Authorization": f"Bearer {paystack_secret}",
            "Content-Type": "application/json"
        }
        
        data = {
            "email": booking.email,
            "amount": int(booking.amount * 100),  # Convert to kobo
            "reference": booking.reference,
            "callback_url": f"{current_app.config.get('SITE_URL')}/booking-success",
            "metadata": {
                "booking_id": booking.id,
                "property_id": booking.property_id,
                "customer_name": booking.name,
                "customer_phone": booking.phone
            }
        }
        
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status'):
                return result['data']['authorization_url']
        
        current_app.logger.error(f"Paystack initialization failed: {response.text}")
        return None
        
    except Exception as e:
        current_app.logger.error(f"Payment initialization error: {e}")
        return None


def verify_payment_status(booking):
    """Verify payment status with Paystack"""
    try:
        paystack_secret = current_app.config.get('PAYSTACK_SECRET_KEY')
        if not paystack_secret:
            return
        
        url = f"https://api.paystack.co/transaction/verify/{booking.reference}"
        headers = {
            "Authorization": f"Bearer {paystack_secret}"
        }
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status') and result.get('data'):
                payment_status = result['data']['status']
                
                if payment_status == 'success' and booking.status == BookingStatus.PENDING:
                    booking.status = BookingStatus.CONFIRMED
                    db.session.commit()
                elif payment_status == 'failed' and booking.status == BookingStatus.PENDING:
                    booking.status = BookingStatus.CANCELLED
                    db.session.commit()
        
    except Exception as e:
        current_app.logger.error(f"Payment verification error: {e}")
