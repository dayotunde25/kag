from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_mail import Message
from flasgger import swag_from
from app.api import api_bp
from app.models import Property, Inquiry, AdminUser
from app import db, mail, limiter


@api_bp.route('/properties/<slug>/inquiry', methods=['POST'])
@limiter.limit("5 per minute")
@swag_from({
    'tags': ['Inquiries'],
    'summary': 'Submit property inquiry',
    'description': 'Submit an inquiry for a specific property',
    'parameters': [
        {'name': 'slug', 'in': 'path', 'type': 'string', 'required': True},
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'name': {'type': 'string'},
                    'email': {'type': 'string', 'format': 'email'},
                    'phone': {'type': 'string'},
                    'message': {'type': 'string'}
                },
                'required': ['name', 'email', 'message']
            }
        }
    ],
    'responses': {
        201: {
            'description': 'Inquiry submitted successfully',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'},
                    'inquiry_id': {'type': 'string'}
                }
            }
        },
        400: {'description': 'Invalid input'},
        404: {'description': 'Property not found'},
        429: {'description': 'Rate limit exceeded'}
    }
})
def submit_inquiry(slug):
    """Submit an inquiry for a property"""
    property_obj = Property.query.filter_by(slug=slug, published=True).first()
    
    if not property_obj:
        return jsonify({'error': 'Property not found'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Validate required fields
    required_fields = ['name', 'email', 'message']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate email format
    import re
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, data['email']):
        return jsonify({'error': 'Invalid email format'}), 400
    
    try:
        # Create inquiry
        inquiry = Inquiry(
            property_id=property_obj.id,
            name=data['name'],
            email=data['email'],
            phone=data.get('phone'),
            message=data['message']
        )
        
        db.session.add(inquiry)
        db.session.commit()
        
        # Send confirmation email (if email backend is configured)
        try:
            send_inquiry_confirmation(inquiry, property_obj)
        except Exception as e:
            # Log error but don't fail the request
            current_app.logger.error(f"Failed to send confirmation email: {e}")
        
        return jsonify({
            'message': 'Inquiry submitted successfully',
            'inquiry_id': inquiry.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Failed to create inquiry: {e}")
        return jsonify({'error': 'Failed to submit inquiry'}), 500


@api_bp.route('/inquiries/', methods=['GET'])
@jwt_required()
@swag_from({
    'tags': ['Inquiries'],
    'summary': 'List inquiries',
    'description': 'Get a paginated list of inquiries (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [
        {'name': 'page', 'in': 'query', 'type': 'integer', 'default': 1},
        {'name': 'per_page', 'in': 'query', 'type': 'integer', 'default': 20},
        {'name': 'property_id', 'in': 'query', 'type': 'string'}
    ],
    'responses': {
        200: {
            'description': 'List of inquiries',
            'schema': {
                'type': 'object',
                'properties': {
                    'inquiries': {
                        'type': 'array',
                        'items': {'$ref': '#/definitions/Inquiry'}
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
def list_inquiries():
    """List inquiries (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)
    
    # Build query
    query = Inquiry.query
    
    # Filter by property if specified
    if request.args.get('property_id'):
        query = query.filter_by(property_id=request.args.get('property_id'))
    
    # Order by created_at desc
    query = query.order_by(Inquiry.created_at.desc())
    
    # Paginate
    pagination = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    inquiries = []
    for inquiry in pagination.items:
        inquiry_data = inquiry.to_dict()
        # Add property information
        if inquiry.property_ref:
            inquiry_data['property'] = {
                'title': inquiry.property_ref.title,
                'slug': inquiry.property_ref.slug,
                'property_code': inquiry.property_ref.property_code
            }
        inquiries.append(inquiry_data)
    
    return jsonify({
        'inquiries': inquiries,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


def send_inquiry_confirmation(inquiry, property_obj):
    """Send confirmation email for inquiry"""
    if current_app.config.get('EMAIL_BACKEND') == 'console':
        # For development, just print to console
        print(f"""
        === INQUIRY CONFIRMATION EMAIL ===
        To: {inquiry.email}
        Subject: Thank you for your inquiry - {property_obj.title}
        
        Dear {inquiry.name},
        
        Thank you for your inquiry about {property_obj.title} ({property_obj.property_code}).
        
        We have received your message:
        "{inquiry.message}"
        
        Our team will contact you shortly at {inquiry.phone or inquiry.email}.
        
        Best regards,
        KAG Homes Nigeria Team
        {current_app.config.get('COMPANY_PHONE')}
        {current_app.config.get('COMPANY_EMAIL')}
        ===================================
        """)
        return
    
    # Send actual email if SMTP is configured
    try:
        msg = Message(
            subject=f"Thank you for your inquiry - {property_obj.title}",
            recipients=[inquiry.email],
            body=f"""
Dear {inquiry.name},

Thank you for your inquiry about {property_obj.title} ({property_obj.property_code}).

We have received your message:
"{inquiry.message}"

Our team will contact you shortly at {inquiry.phone or inquiry.email}.

Best regards,
KAG Homes Nigeria Team
{current_app.config.get('COMPANY_PHONE')}
{current_app.config.get('COMPANY_EMAIL')}
            """
        )
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f"Failed to send email: {e}")
        raise
