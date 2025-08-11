from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from flasgger import swag_from
from app.api import api_bp
from app.models import BlogPost, AdminUser
from app import db


@api_bp.route('/blog/', methods=['GET'])
@swag_from({
    'tags': ['Blog'],
    'summary': 'List blog posts',
    'description': 'Get a paginated list of published blog posts',
    'parameters': [
        {'name': 'page', 'in': 'query', 'type': 'integer', 'default': 1},
        {'name': 'per_page', 'in': 'query', 'type': 'integer', 'default': 10},
        {'name': 'tag', 'in': 'query', 'type': 'string'}
    ],
    'responses': {
        200: {
            'description': 'List of blog posts',
            'schema': {
                'type': 'object',
                'properties': {
                    'posts': {
                        'type': 'array',
                        'items': {'$ref': '#/definitions/BlogPost'}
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
def list_blog_posts():
    """List published blog posts"""
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 50)
    
    # Build query
    query = BlogPost.query.filter_by(published=True)
    
    # Filter by tag if specified
    if request.args.get('tag'):
        tag = request.args.get('tag')
        query = query.filter(BlogPost.tags.contains([tag]))
    
    # Order by published_at desc
    query = query.order_by(BlogPost.published_at.desc())
    
    # Paginate
    pagination = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    posts = [post.to_dict() for post in pagination.items]
    
    return jsonify({
        'posts': posts,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


@api_bp.route('/blog/<slug>', methods=['GET'])
@swag_from({
    'tags': ['Blog'],
    'summary': 'Get blog post details',
    'description': 'Get detailed information about a specific blog post',
    'parameters': [
        {'name': 'slug', 'in': 'path', 'type': 'string', 'required': True}
    ],
    'responses': {
        200: {
            'description': 'Blog post details',
            'schema': {'$ref': '#/definitions/BlogPost'}
        },
        404: {'description': 'Blog post not found'}
    }
})
def get_blog_post(slug):
    """Get blog post details by slug"""
    post = BlogPost.query.filter_by(slug=slug, published=True).first()
    
    if not post:
        return jsonify({'error': 'Blog post not found'}), 404
    
    return jsonify(post.to_dict()), 200


@api_bp.route('/blog/', methods=['POST'])
@jwt_required()
@swag_from({
    'tags': ['Blog'],
    'summary': 'Create blog post',
    'description': 'Create a new blog post (admin only)',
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
                'excerpt': {'type': 'string'},
                'body': {'type': 'string'},
                'author': {'type': 'string'},
                'featured_image': {'type': 'string'},
                'tags': {'type': 'array', 'items': {'type': 'string'}},
                'published': {'type': 'boolean'}
            },
            'required': ['title', 'slug', 'body']
        }
    }],
    'responses': {
        201: {
            'description': 'Blog post created successfully',
            'schema': {'$ref': '#/definitions/BlogPost'}
        },
        400: {'description': 'Invalid input'},
        401: {'description': 'Unauthorized'},
        409: {'description': 'Slug already exists'}
    }
})
def create_blog_post():
    """Create a new blog post (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Check required fields
    required_fields = ['title', 'slug', 'body']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check if slug already exists
    if BlogPost.query.filter_by(slug=data['slug']).first():
        return jsonify({'error': 'Slug already exists'}), 409
    
    try:
        from datetime import datetime
        
        post = BlogPost(
            title=data['title'],
            slug=data['slug'],
            excerpt=data.get('excerpt'),
            body=data['body'],
            author=data.get('author', current_user.name),
            featured_image=data.get('featured_image'),
            tags=data.get('tags', []),
            published=data.get('published', False)
        )
        
        if post.published:
            post.published_at = datetime.utcnow()
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify(post.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create blog post'}), 500


@api_bp.route('/blog/<post_id>', methods=['PUT'])
@jwt_required()
@swag_from({
    'tags': ['Blog'],
    'summary': 'Update blog post',
    'description': 'Update an existing blog post (admin only)',
    'security': [{'Bearer': []}],
    'parameters': [
        {'name': 'post_id', 'in': 'path', 'type': 'string', 'required': True},
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'title': {'type': 'string'},
                    'slug': {'type': 'string'},
                    'excerpt': {'type': 'string'},
                    'body': {'type': 'string'},
                    'author': {'type': 'string'},
                    'featured_image': {'type': 'string'},
                    'tags': {'type': 'array', 'items': {'type': 'string'}},
                    'published': {'type': 'boolean'}
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Blog post updated successfully',
            'schema': {'$ref': '#/definitions/BlogPost'}
        },
        400: {'description': 'Invalid input'},
        401: {'description': 'Unauthorized'},
        404: {'description': 'Blog post not found'},
        409: {'description': 'Slug already exists'}
    }
})
def update_blog_post(post_id):
    """Update an existing blog post (admin only)"""
    current_user_id = get_jwt_identity()
    current_user = AdminUser.query.get(current_user_id)
    
    if not current_user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    post = BlogPost.query.get(post_id)
    if not post:
        return jsonify({'error': 'Blog post not found'}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        from datetime import datetime
        
        # Check if slug is being changed and if it already exists
        if 'slug' in data and data['slug'] != post.slug:
            if BlogPost.query.filter_by(slug=data['slug']).first():
                return jsonify({'error': 'Slug already exists'}), 409
        
        # Update fields
        if 'title' in data:
            post.title = data['title']
        if 'slug' in data:
            post.slug = data['slug']
        if 'excerpt' in data:
            post.excerpt = data['excerpt']
        if 'body' in data:
            post.body = data['body']
        if 'author' in data:
            post.author = data['author']
        if 'featured_image' in data:
            post.featured_image = data['featured_image']
        if 'tags' in data:
            post.tags = data['tags']
        if 'published' in data:
            was_published = post.published
            post.published = data['published']
            # Set published_at if publishing for the first time
            if not was_published and post.published:
                post.published_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify(post.to_dict()), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update blog post'}), 500
