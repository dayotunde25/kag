from datetime import datetime
from flask import request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from flasgger import swag_from
from app.api import api_bp
from app.models import AdminUser
from app import db


@api_bp.route('/auth/login', methods=['POST'])
@swag_from({
    'tags': ['Authentication'],
    'summary': 'Admin login',
    'description': 'Authenticate admin user and return JWT token',
    'parameters': [{
        'name': 'body',
        'in': 'body',
        'required': True,
        'schema': {
            'type': 'object',
            'properties': {
                'email': {'type': 'string', 'format': 'email'},
                'password': {'type': 'string'}
            },
            'required': ['email', 'password']
        }
    }],
    'responses': {
        200: {
            'description': 'Login successful',
            'schema': {
                'type': 'object',
                'properties': {
                    'access_token': {'type': 'string'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'string'},
                            'email': {'type': 'string'},
                            'name': {'type': 'string'},
                            'role': {'type': 'string'}
                        }
                    }
                }
            }
        },
        401: {'description': 'Invalid credentials'},
        400: {'description': 'Missing email or password'}
    }
})
def login():
    """Admin login endpoint"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    user = AdminUser.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']) or not user.active:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'role': user.role
        }
    }), 200


@api_bp.route('/auth/register', methods=['POST'])
@jwt_required()
@swag_from({
    'tags': ['Authentication'],
    'summary': 'Register new admin user',
    'description': 'Create a new admin user (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [{
        'name': 'body',
        'in': 'body',
        'required': True,
        'schema': {
            'type': 'object',
            'properties': {
                'email': {'type': 'string', 'format': 'email'},
                'password': {'type': 'string'},
                'name': {'type': 'string'},
                'role': {'type': 'string', 'default': 'admin'}
            },
            'required': ['email', 'password', 'name']
        }
    }],
    'responses': {
        201: {
            'description': 'User created successfully',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'},
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'string'},
                            'email': {'type': 'string'},
                            'name': {'type': 'string'},
                            'role': {'type': 'string'}
                        }
                    }
                }
            }
        },
        400: {'description': 'Invalid input or email already exists'},
        403: {'description': 'Insufficient permissions'}
    }
})
def register():
    """Register new admin user (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'error': 'Email, password, and name are required'}), 400
    
    # Check if user already exists
    if AdminUser.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    # Create new user
    user = AdminUser(
        email=data['email'],
        name=data['name'],
        role=data.get('role', 'admin')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User created successfully',
        'user': user.to_dict()
    }), 201


@api_bp.route('/auth/me', methods=['GET'])
@jwt_required()
@swag_from({
    'tags': ['Authentication'],
    'summary': 'Get current user info',
    'description': 'Get information about the currently authenticated user',
    'security': [{'Bearer': []}],
    'responses': {
        200: {
            'description': 'User information',
            'schema': {
                'type': 'object',
                'properties': {
                    'id': {'type': 'string'},
                    'email': {'type': 'string'},
                    'name': {'type': 'string'},
                    'role': {'type': 'string'},
                    'active': {'type': 'boolean'},
                    'created_at': {'type': 'string'},
                    'last_login': {'type': 'string'}
                }
            }
        },
        401: {'description': 'Invalid or expired token'}
    }
})
def get_current_user():
    """Get current user information"""
    current_user_id = get_jwt_identity()
    user = AdminUser.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200
