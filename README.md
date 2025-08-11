# KAG Homes Nigeria - Real Estate Website

A complete, production-ready real estate website and admin backend for Nigerian property developers. Built with Python/Flask, featuring responsive design, payment integration, and comprehensive property management.

## 🏠 Project Overview

KAG Homes Nigeria is a full-stack real estate platform that includes:

- **Public Website**: Property listings, search, detailed views, blog, and inquiry system
- **Admin Dashboard**: Complete property, user, and content management
- **REST API**: Full API with OpenAPI/Swagger documentation
- **Payment Integration**: Paystack integration for property bookings
- **SEO Optimized**: Dynamic meta tags, sitemap.xml, and robots.txt
- **Mobile Responsive**: Tailwind CSS with mobile-first design

## 🚀 Features

### Public Website
- ✅ Homepage with hero section, quick search, and featured properties
- ✅ Property listings with advanced filters and pagination
- ✅ Property detail pages with image gallery, maps, and inquiry forms
- ✅ Blog module with categorized posts
- ✅ About, Services, and Contact pages
- ✅ WhatsApp integration for instant communication
- ✅ SEO-friendly URLs and meta tags

### Admin Dashboard
- ✅ Property management (CRUD operations)
- ✅ Image upload and management
- ✅ Blog post management
- ✅ Testimonial management
- ✅ Inquiry and booking management
- ✅ User management with role-based access

### API Features
- ✅ RESTful API endpoints
- ✅ JWT authentication
- ✅ OpenAPI/Swagger documentation
- ✅ Rate limiting and security
- ✅ Comprehensive error handling

### Technical Features
- ✅ Payment integration (Paystack)
- ✅ Email notifications
- ✅ File upload and management
- ✅ Interactive maps (Leaflet)
- ✅ Responsive design
- ✅ Database migrations
- ✅ Comprehensive testing suite
- ✅ CI/CD pipeline

## 🛠 Tech Stack

- **Backend**: Python 3.11+, Flask 2.3+
- **Database**: SQLite (development), PostgreSQL (production)
- **Frontend**: HTML5, Tailwind CSS, Alpine.js
- **Maps**: Leaflet + OpenStreetMap
- **Payment**: Paystack
- **Authentication**: JWT
- **Testing**: pytest, Playwright
- **CI/CD**: GitHub Actions
- **Deployment**: Gunicorn, Nginx

## 📋 Prerequisites

- Python 3.9+ (3.11+ recommended)
- pip (Python package manager)
- Git
- PostgreSQL (for production)

## 🔧 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/kag-homes-nigeria.git
cd kag-homes-nigeria
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your configuration
# Required variables:
# - SECRET_KEY: Your Flask secret key
# - JWT_SECRET_KEY: JWT secret for authentication
# - DATABASE_URL: Database connection string
# - PAYSTACK_SECRET_KEY: Paystack secret key (optional)
# - MAIL_* variables: Email configuration
```

### 5. Database Setup

```bash
# Initialize database
python app.py init-db

# Seed with demo data
python app.py seed-data
```

### 6. Run the Application

```bash
# Development server
python app.py

# Or using Flask CLI
flask run
```

The application will be available at `http://localhost:5000`

## 🔑 Default Admin Credentials

- **Email**: admin@kaghomes.ng
- **Password**: admin123

⚠️ **Important**: Change these credentials immediately in production!

## 🧪 Running Tests

### Unit Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_models.py -v
```

### Linting
```bash
# Check code style
flake8 .

# Format code
black .
```

### End-to-End Tests
```bash
# Install Playwright
playwright install

# Run E2E tests (when implemented)
pytest tests/e2e/ -v
```

## 📚 API Documentation

The API documentation is available at:
- **Swagger UI**: `http://localhost:5000/api/docs/`
- **OpenAPI Spec**: `http://localhost:5000/apispec.json`

### Key API Endpoints

#### Authentication
- `POST /api/auth/login` - Admin login
- `GET /api/auth/me` - Get current user
- `POST /api/auth/register` - Register new admin (admin only)

#### Properties
- `GET /api/properties/` - List properties (with filters)
- `GET /api/properties/{slug}` - Get property details
- `POST /api/properties/` - Create property (admin only)
- `PUT /api/properties/{id}` - Update property (admin only)

#### Inquiries
- `POST /api/properties/{slug}/inquiry` - Submit property inquiry
- `GET /api/inquiries/` - List inquiries (admin only)

#### Bookings
- `POST /api/bookings/` - Create booking with payment
- `GET /api/bookings/{id}/status` - Check booking status
- `GET /api/bookings/` - List bookings (admin only)

#### Content
- `GET /api/testimonials/` - List testimonials
- `GET /api/blog/` - List blog posts
- `GET /api/blog/{slug}` - Get blog post details

## 🚀 Deployment

### VPS Deployment (Ubuntu/Debian)

#### 1. Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3 python3-pip python3-venv nginx postgresql postgresql-contrib -y

# Create application user
sudo adduser kag-homes
sudo usermod -aG sudo kag-homes
```

#### 2. Application Deployment
```bash
# Switch to app user
sudo su - kag-homes

# Clone repository
git clone https://github.com/your-username/kag-homes-nigeria.git
cd kag-homes-nigeria

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# Configure environment
cp .env.example .env
# Edit .env with production values
```

#### 3. Database Setup
```bash
# Create PostgreSQL database
sudo -u postgres createdb kag_homes
sudo -u postgres createuser kag_homes_user
sudo -u postgres psql -c "ALTER USER kag_homes_user PASSWORD 'your_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE kag_homes TO kag_homes_user;"

# Update DATABASE_URL in .env
# DATABASE_URL=postgresql://kag_homes_user:your_password@localhost/kag_homes

# Initialize database
python app.py init-db
python app.py seed-data
```

#### 4. Gunicorn Service
```bash
# Create systemd service file
sudo nano /etc/systemd/system/kag-homes.service
```

Add the following content:
```ini
[Unit]
Description=KAG Homes Nigeria Flask App
After=network.target

[Service]
User=kag-homes
Group=www-data
WorkingDirectory=/home/kag-homes/kag-homes-nigeria
Environment="PATH=/home/kag-homes/kag-homes-nigeria/venv/bin"
ExecStart=/home/kag-homes/kag-homes-nigeria/venv/bin/gunicorn --workers 3 --bind unix:kag-homes.sock -m 007 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable kag-homes
sudo systemctl start kag-homes
```

#### 5. Nginx Configuration
```bash
# Create Nginx site configuration
sudo nano /etc/nginx/sites-available/kag-homes
```

Add the following content:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/kag-homes/kag-homes-nigeria/kag-homes.sock;
    }

    location /static {
        alias /home/kag-homes/kag-homes-nigeria/app/static;
    }

    location /uploads {
        alias /home/kag-homes/kag-homes-nigeria/instance/static/uploads;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/kag-homes /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

#### 6. SSL Certificate (Let's Encrypt)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Managed Hosting (Render, DigitalOcean App Platform)

#### Render Deployment

1. **Connect Repository**: Link your GitHub repository to Render
2. **Configure Build**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
3. **Environment Variables**: Add all required environment variables
4. **Database**: Use Render PostgreSQL add-on
5. **Static Files**: Configure static file serving

#### DigitalOcean App Platform

1. **Create App**: Connect GitHub repository
2. **Configure Component**:
   - Type: Web Service
   - Build Command: `pip install -r requirements.txt`
   - Run Command: `gunicorn --worker-tmp-dir /dev/shm app:app`
3. **Database**: Add PostgreSQL database component
4. **Environment Variables**: Configure in app settings

## 🔒 Security Considerations

- ✅ Input validation and sanitization
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ XSS protection
- ✅ CSRF protection
- ✅ Rate limiting
- ✅ Secure password hashing
- ✅ JWT token authentication
- ✅ HTTPS enforcement (production)
- ✅ Environment variable security

## 📊 Performance Optimization

- ✅ Database query optimization
- ✅ Image optimization and lazy loading
- ✅ CDN-ready static assets
- ✅ Gzip compression
- ✅ Browser caching headers
- ✅ Database connection pooling

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- **Email**: support@kaghomes.ng
- **Phone**: +234-800-123-4567
- **Documentation**: Check the `/docs` folder for detailed guides

## 🙏 Acknowledgments

- Flask community for the excellent framework
- Tailwind CSS for the utility-first CSS framework
- Leaflet for the mapping solution
- Paystack for payment processing
- All contributors and testers

---

**Built with ❤️ for the Nigerian real estate market**
