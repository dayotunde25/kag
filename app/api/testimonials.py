from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from app.api import api_bp
from app.models import Testimonial, AdminUser
from app import db


@api_bp.route('/testimonials/', methods=['GET'])
@swag_from({
    'tags': ['Testimonials'],
    'summary': 'List testimonials',
    'description': 'Get a list of published testimonials',
    'parameters': [
        {'name': 'limit', 'in': 'query', 'type': 'integer', 'default': 10}
    ],
    'responses': {
        200: {
            'description': 'List of testimonials',
            'schema': {
                'type': 'object',
                'properties': {
                    'testimonials': {
                        'type': 'array',
                        'items': {'$ref': '#/definitions/Testimonial'}
                    }
                }
            }
        }
    }
})
def list_testimonials():
    """List published testimonials"""
    limit = min(request.args.get('limit', 10, type=int), 50)
    
    testimonials = Testimonial.query.filter_by(published=True)\
        .order_by(Testimonial.created_at.desc())\
        .limit(limit)\
        .all()
    
    return jsonify({
        'testimonials': [testimonial.to_dict() for testimonial in testimonials]
    }), 200


@api_bp.route('/testimonials/', methods=['POST'])
@jwt_required()
@swag_from({
    'tags': ['Testimonials'],
    'summary': 'Create testimonial',
    'description': 'Create a new testimonial (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [{
        'name': 'body',
        'in': 'body',
        'required': True,
        'schema': {
            'type': 'object',
            'properties': {
                'name': {'type': 'string'},
                'role': {'type': 'string'},
                'content': {'type': 'string'},
                'photo': {'type': 'string'},
                'published': {'type': 'boolean'}
            },
            'required': ['name', 'content']
        }
    }],
    'responses': {
        201: {
            'description': 'Testimonial created successfully',
            'schema': {'$ref': '#/definitions/Testimonial'}
        },
        400: {'description': 'Invalid input'},
        401: {'description': 'Unauthorized'}
    }
})
def create_testimonial():
    """Create a new testimonial (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Check required fields
    required_fields = ['name', 'content']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        testimonial = Testimonial(
            name=data['name'],
            role=data.get('role'),
            content=data['content'],
            photo=data.get('photo'),
            published=data.get('published', False)
        )
        
        db.session.add(testimonial)
        db.session.commit()
        
        return jsonify(testimonial.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create testimonial'}), 500


@api_bp.route('/testimonials/<testimonial_id>', methods=['PUT'])
@jwt_required()
@swag_from({
    'tags': ['Testimonials'],
    'summary': 'Update testimonial',
    'description': 'Update an existing testimonial (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [
        {'name': 'testimonial_id', 'in': 'path', 'type': 'string', 'required': True},
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'name': {'type': 'string'},
                    'role': {'type': 'string'},
                    'content': {'type': 'string'},
                    'photo': {'type': 'string'},
                    'published': {'type': 'boolean'}
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Testimonial updated successfully',
            'schema': {'$ref': '#/definitions/Testimonial'}
        },
        400: {'description': 'Invalid input'},
        401: {'description': 'Unauthorized'},
        404: {'description': 'Testimonial not found'}
    }
})
def update_testimonial(testimonial_id):
    """Update an existing testimonial (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    testimonial = Testimonial.query.get(testimonial_id)
    if not testimonial:
        return jsonify({'error': 'Testimonial not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        # Update fields
        if 'name' in data:
            testimonial.name = data['name']
        if 'role' in data:
            testimonial.role = data['role']
        if 'content' in data:
            testimonial.content = data['content']
        if 'photo' in data:
            testimonial.photo = data['photo']
        if 'published' in data:
            testimonial.published = data['published']
        
        db.session.commit()
        
        return jsonify(testimonial.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update testimonial'}), 500


@api_bp.route('/testimonials/<testimonial_id>', methods=['DELETE'])
@jwt_required()
@swag_from({
    'tags': ['Testimonials'],
    'summary': 'Delete testimonial',
    'description': 'Delete a testimonial (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [
        {'name': 'testimonial_id', 'in': 'path', 'type': 'string', 'required': True}
    ],
    'responses': {
        200: {'description': 'Testimonial deleted successfully'},
        401: {'description': 'Unauthorized'},
        404: {'description': 'Testimonial not found'}
    }
})
def delete_testimonial(testimonial_id):
    """Delete a testimonial (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    testimonial = Testimonial.query.get(testimonial_id)
    if not testimonial:
        return jsonify({'error': 'Testimonial not found'}), 404
    
    try:
        db.session.delete(testimonial)
        db.session.commit()
        
        return jsonify({'message': 'Testimonial deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete testimonial'}), 500
