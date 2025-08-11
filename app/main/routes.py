from flask import render_template, request, jsonify, current_app, send_from_directory
from app.main import main_bp
from app.models import Property, Testimonial, BlogPost, PropertyType, PropertyStatus
from app import db


@main_bp.route('/')
def index():
    """Homepage"""
    # Get featured properties (latest 6 published)
    featured_properties = Property.query.filter_by(published=True)\
        .order_by(Property.created_at.desc())\
        .limit(6)\
        .all()
    
    # Get testimonials
    testimonials = Testimonial.query.filter_by(published=True)\
        .order_by(Testimonial.created_at.desc())\
        .limit(6)\
        .all()
    
    # Get latest blog posts
    blog_posts = BlogPost.query.filter_by(published=True)\
        .order_by(BlogPost.published_at.desc())\
        .limit(3)\
        .all()
    
    return render_template('main/index.html',
                         featured_properties=featured_properties,
                         testimonials=testimonials,
                         blog_posts=blog_posts)


@main_bp.route('/properties')
def properties():
    """Property listings page"""
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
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
            db.or_(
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
    properties = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get unique cities and states for filters
    cities = db.session.query(Property.city).filter(Property.published == True, Property.city.isnot(None)).distinct().all()
    cities = [city[0] for city in cities if city[0]]
    
    states = db.session.query(Property.state).filter(Property.published == True, Property.state.isnot(None)).distinct().all()
    states = [state[0] for state in states if state[0]]
    
    return render_template('main/properties.html',
                         properties=properties,
                         cities=cities,
                         states=states,
                         property_types=PropertyType,
                         property_statuses=PropertyStatus,
                         current_filters=request.args)


@main_bp.route('/properties/<slug>')
def property_detail(slug):
    """Property detail page"""
    property_obj = Property.query.filter_by(slug=slug, published=True).first_or_404()
    
    # Get related properties (same city, different property)
    related_properties = Property.query.filter(
        Property.city == property_obj.city,
        Property.id != property_obj.id,
        Property.published == True
    ).limit(3).all()
    
    return render_template('main/property_detail.html',
                         property=property_obj,
                         related_properties=related_properties)


@main_bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html')


@main_bp.route('/services')
def services():
    """Services page"""
    return render_template('main/services.html')


@main_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('main/contact.html')


@main_bp.route('/blog')
def blog():
    """Blog listing page"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Build query
    query = BlogPost.query.filter_by(published=True)
    
    # Filter by tag if specified
    if request.args.get('tag'):
        tag = request.args.get('tag')
        query = query.filter(BlogPost.tags.contains([tag]))
    
    # Order by published_at desc
    query = query.order_by(BlogPost.published_at.desc())
    
    # Paginate
    posts = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get all tags for filter
    all_posts = BlogPost.query.filter_by(published=True).all()
    all_tags = set()
    for post in all_posts:
        if post.tags:
            all_tags.update(post.tags)
    
    return render_template('main/blog.html',
                         posts=posts,
                         all_tags=sorted(all_tags),
                         current_tag=request.args.get('tag'))


@main_bp.route('/blog/<slug>')
def blog_post(slug):
    """Blog post detail page"""
    post = BlogPost.query.filter_by(slug=slug, published=True).first_or_404()
    
    # Get related posts (same tags)
    related_posts = []
    if post.tags:
        related_posts = BlogPost.query.filter(
            BlogPost.tags.op('&&')(post.tags),  # PostgreSQL array overlap
            BlogPost.id != post.id,
            BlogPost.published == True
        ).limit(3).all()
    
    return render_template('main/blog_post.html',
                         post=post,
                         related_posts=related_posts)


@main_bp.route('/sitemap.xml')
def sitemap():
    """Generate sitemap.xml"""
    from flask import Response
    from datetime import datetime
    
    # Get all published content
    properties = Property.query.filter_by(published=True).all()
    blog_posts = BlogPost.query.filter_by(published=True).all()
    
    # Generate sitemap XML
    sitemap_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>{}/</loc>
        <lastmod>{}</lastmod>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>
    <url>
        <loc>{}/properties</loc>
        <lastmod>{}</lastmod>
        <changefreq>daily</changefreq>
        <priority>0.9</priority>
    </url>
    <url>
        <loc>{}/about</loc>
        <lastmod>{}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.7</priority>
    </url>
    <url>
        <loc>{}/services</loc>
        <lastmod>{}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.7</priority>
    </url>
    <url>
        <loc>{}/contact</loc>
        <lastmod>{}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.7</priority>
    </url>
    <url>
        <loc>{}/blog</loc>
        <lastmod>{}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>'''.format(
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d'),
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d'),
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d'),
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d'),
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d'),
        current_app.config['SITE_URL'],
        datetime.now().strftime('%Y-%m-%d')
    )
    
    # Add properties
    for property_obj in properties:
        sitemap_xml += f'''
    <url>
        <loc>{current_app.config['SITE_URL']}/properties/{property_obj.slug}</loc>
        <lastmod>{property_obj.updated_at.strftime('%Y-%m-%d')}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>'''
    
    # Add blog posts
    for post in blog_posts:
        sitemap_xml += f'''
    <url>
        <loc>{current_app.config['SITE_URL']}/blog/{post.slug}</loc>
        <lastmod>{post.updated_at.strftime('%Y-%m-%d')}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.6</priority>
    </url>'''
    
    sitemap_xml += '\n</urlset>'
    
    return Response(sitemap_xml, mimetype='application/xml')


@main_bp.route('/robots.txt')
def robots():
    """Generate robots.txt"""
    from flask import Response
    
    robots_txt = f'''User-agent: *
Allow: /

Sitemap: {current_app.config['SITE_URL']}/sitemap.xml'''
    
    return Response(robots_txt, mimetype='text/plain')


@main_bp.route('/uploads/<path:filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    upload_dir = current_app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_dir, filename)
