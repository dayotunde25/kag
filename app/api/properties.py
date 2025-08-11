from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from sqlalchemy import and_, or_
from app.api import api_bp
from app.models import Property, PropertyImage, AdminUser, PropertyType, PropertyStatus
from app import db


@api_bp.route('/properties/', methods=['GET'])
@swag_from({
    'tags': ['Properties'],
    'summary': 'List properties',
    'description': 'Get a paginated list of properties with optional filters',
    'parameters': [
        {'name': 'page', 'in': 'query', 'type': 'integer', 'default': 1},
        {'name': 'per_page', 'in': 'query', 'type': 'integer', 'default': 12},
        {'name': 'city', 'in': 'query', 'type': 'string'},
        {'name': 'type', 'in': 'query', 'type': 'string', 'enum': ['LAND', 'HOUSE', 'COMMERCIAL']},
        {'name': 'status', 'in': 'query', 'type': 'string', 'enum': ['FOR_SALE', 'FOR_RENT', 'SOLD']},
        {'name': 'min_price', 'in': 'query', 'type': 'number'},
        {'name': 'max_price', 'in': 'query', 'type': 'number'},
        {'name': 'search', 'in': 'query', 'type': 'string'}
    ],
    'responses': {
        200: {
            'description': 'List of properties',
            'schema': {
                'type': 'object',
                'properties': {
                    'properties': {
                        'type': 'array',
                        'items': {'$ref': '#/definitions/Property'}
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
        }
    }
})
def list_properties():
    """List properties with pagination and filters"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 12, type=int), 100)
    
    # Build query
    query = Property.query.filter_by(published=True)
    
    # Apply filters
    if request.args.get('city'):
        query = query.filter(Property.city.ilike(f"%{request.args.get('city')}%"))
    
    if request.args.get('type'):
        try:
            property_type = PropertyType(request.args.get('type'))
            query = query.filter(Property.property_type == property_type)
        except ValueError:
            pass
    
    if request.args.get('status'):
        try:
            status = PropertyStatus(request.args.get('status'))
            query = query.filter(Property.status == status)
        except ValueError:
            pass
    
    if request.args.get('min_price'):
        query = query.filter(Property.price >= request.args.get('min_price', type=float))
    
    if request.args.get('max_price'):
        query = query.filter(Property.price <= request.args.get('max_price', type=float))
    
    if request.args.get('search'):
        search_term = f"%{request.args.get('search')}%"
        query = query.filter(
            or_(
                Property.title.ilike(search_term),
                Property.description.ilike(search_term),
                Property.address_line1.ilike(search_term),
                Property.city.ilike(search_term),
                Property.state.ilike(search_term)
            )
        )
    
    # Order by created_at desc
    query = query.order_by(Property.created_at.desc())
    
    # Paginate
    pagination = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    properties = [prop.to_dict() for prop in pagination.items]
    
    return jsonify({
        'properties': properties,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


@api_bp.route('/properties/<slug>', methods=['GET'])
@swag_from({
    'tags': ['Properties'],
    'summary': 'Get property details',
    'description': 'Get detailed information about a specific property',
    'parameters': [
        {'name': 'slug', 'in': 'path', 'type': 'string', 'required': True}
    ],
    'responses': {
        200: {
            'description': 'Property details',
            'schema': {'$ref': '#/definitions/Property'}
        },
        404: {'description': 'Property not found'}
    }
})
def get_property(slug):
    """Get property details by slug"""
    property_obj = Property.query.filter_by(slug=slug, published=True).first()
    
    if not property_obj:
        return jsonify({'error': 'Property not found'}), 404
    
    return jsonify(property_obj.to_dict()), 200


@api_bp.route('/properties/', methods=['POST'])
@jwt_required()
@swag_from({
    'tags': ['Properties'],
    'summary': 'Create property',
    'description': 'Create a new property (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [{
        'name': 'body',
        'in': 'body',
        'required': True,
        'schema': {
            'type': 'object',
            'properties': {
                'title': {'type': 'string'},
                'slug': {'type': 'string'},
                'property_code': {'type': 'string'},
                'description': {'type': 'string'},
                'price': {'type': 'number'},
                'property_type': {'type': 'string', 'enum': ['LAND', 'HOUSE', 'COMMERCIAL']},
                'status': {'type': 'string', 'enum': ['FOR_SALE', 'FOR_RENT', 'SOLD']},
                'land_size': {'type': 'string'},
                'bedrooms': {'type': 'integer'},
                'bathrooms': {'type': 'integer'},
                'parking_spaces': {'type': 'integer'},
                'features': {'type': 'array'},
                'address_line1': {'type': 'string'},
                'address_line2': {'type': 'string'},
                'city': {'type': 'string'},
                'state': {'type': 'string'},
                'latitude': {'type': 'number'},
                'longitude': {'type': 'number'},
                'published': {'type': 'boolean'}
            },
            'required': ['title', 'slug', 'property_code', 'price', 'property_type', 'status']
        }
    }],
    'responses': {
        201: {
            'description': 'Property created successfully',
            'schema': {'$ref': '#/definitions/Property'}
        },
        400: {'description': 'Invalid input'},
        401: {'description': 'Unauthorized'},
        409: {'description': 'Property code or slug already exists'}
    }
})
def create_property():
    """Create a new property (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Check required fields
    required_fields = ['title', 'slug', 'property_code', 'price', 'property_type', 'status']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check if slug or property_code already exists
    if Property.query.filter_by(slug=data['slug']).first():
        return jsonify({'error': 'Slug already exists'}), 409
    
    if Property.query.filter_by(property_code=data['property_code']).first():
        return jsonify({'error': 'Property code already exists'}), 409
    
    try:
        # Create property
        property_obj = Property(
            title=data['title'],
            slug=data['slug'],
            property_code=data['property_code'],
            description=data.get('description'),
            price=data['price'],
            property_type=PropertyType(data['property_type']),
            status=PropertyStatus(data['status']),
            land_size=data.get('land_size'),
            bedrooms=data.get('bedrooms'),
            bathrooms=data.get('bathrooms'),
            parking_spaces=data.get('parking_spaces'),
            features=data.get('features'),
            address_line1=data.get('address_line1'),
            address_line2=data.get('address_line2'),
            city=data.get('city'),
            state=data.get('state'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            published=data.get('published', False)
        )
        
        db.session.add(property_obj)
        db.session.commit()
        
        return jsonify(property_obj.to_dict()), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create property'}), 500
