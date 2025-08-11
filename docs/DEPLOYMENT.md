# Deployment Guide - KAG Homes Nigeria

This guide covers deployment options for the KAG Homes Nigeria real estate website.

## Table of Contents

1. [VPS Deployment (Ubuntu/Debian)](#vps-deployment)
2. [Managed Hosting (Render)](#render-deployment)
3. [DigitalOcean App Platform](#digitalocean-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Environment Variables](#environment-variables)
6. [SSL Certificate Setup](#ssl-certificate)
7. [Monitoring and Maintenance](#monitoring)

## VPS Deployment (Ubuntu/Debian) {#vps-deployment}

### Prerequisites

- Ubuntu 20.04+ or Debian 11+ server
- Root or sudo access
- Domain name pointed to your server

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3 python3-pip python3-venv nginx postgresql postgresql-contrib git curl

# Install Node.js (for any frontend build tools)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Create application user
sudo adduser --disabled-password --gecos '' kag-homes
sudo usermod -aG sudo kag-homes
```

### Step 2: Database Setup

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE kag_homes;
CREATE USER kag_homes_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE kag_homes TO kag_homes_user;
ALTER USER kag_homes_user CREATEDB;
\q
```

### Step 3: Application Deployment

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
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# Create environment file
cp .env.example .env
nano .env  # Edit with your configuration
```

### Step 4: Environment Configuration

Edit `.env` file:

```bash
# Production settings
FLASK_ENV=production
DEBUG=False
SECRET_KEY=your-very-secure-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here

# Database
DATABASE_URL=postgresql://kag_homes_user:your_secure_password@localhost/kag_homes

# Email (Gmail example)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_DEFAULT_SENDER=your-email@gmail.com

# Payment (Paystack)
PAYSTACK_SECRET_KEY=sk_live_your_paystack_secret_key
PAYSTACK_PUBLIC_KEY=pk_live_your_paystack_public_key
PAYMENT_ENABLED=True

# Site configuration
SITE_NAME=KAG Homes Nigeria
SITE_URL=https://your-domain.com
COMPANY_PHONE=+234-800-123-4567
COMPANY_EMAIL=info@your-domain.com
COMPANY_ADDRESS=Your Company Address
WHATSAPP_NUMBER=2348001234567
```

### Step 5: Initialize Database

```bash
# Initialize database
python app.py init-db

# Seed with demo data (optional)
python app.py seed-data
```

### Step 6: Gunicorn Service

Create systemd service file:

```bash
sudo nano /etc/systemd/system/kag-homes.service
```

Add content:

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
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable kag-homes
sudo systemctl start kag-homes
sudo systemctl status kag-homes
```

### Step 7: Nginx Configuration

Create Nginx configuration:

```bash
sudo nano /etc/nginx/sites-available/kag-homes
```

Add content:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 16M;

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/kag-homes/kag-homes-nigeria/kag-homes.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /home/kag-homes/kag-homes-nigeria/app/static;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    location /uploads {
        alias /home/kag-homes/kag-homes-nigeria/instance/static/uploads;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/kag-homes /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

### Step 8: SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# Test auto-renewal
sudo certbot renew --dry-run

# Setup auto-renewal cron job
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

## Render Deployment {#render-deployment}

### Step 1: Prepare Repository

1. Ensure your code is pushed to GitHub
2. Add `render.yaml` to your repository root:

```yaml
services:
  - type: web
    name: kag-homes
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app
    envVars:
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
      - key: JWT_SECRET_KEY
        generateValue: true
      - key: DATABASE_URL
        fromDatabase:
          name: kag-homes-db
          property: connectionString
      - key: PAYMENT_ENABLED
        value: "True"

databases:
  - name: kag-homes-db
    databaseName: kag_homes
    user: kag_homes_user
```

### Step 2: Deploy on Render

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Name**: kag-homes
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Add environment variables
6. Deploy

## DigitalOcean App Platform {#digitalocean-deployment}

### Step 1: App Specification

Create `.do/app.yaml`:

```yaml
name: kag-homes-nigeria
services:
- name: web
  source_dir: /
  github:
    repo: your-username/kag-homes-nigeria
    branch: main
  run_command: gunicorn --worker-tmp-dir /dev/shm app:app
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: FLASK_ENV
    value: production
  - key: SECRET_KEY
    type: SECRET
  - key: JWT_SECRET_KEY
    type: SECRET
  - key: DATABASE_URL
    value: ${db.DATABASE_URL}

databases:
- name: db
  engine: PG
  num_nodes: 1
  size: db-s-dev-database
  version: "13"
```

### Step 2: Deploy

1. Go to DigitalOcean Apps
2. Create new app from GitHub
3. Use the app specification above
4. Configure environment variables
5. Deploy

## Docker Deployment {#docker-deployment}

### Using Docker Compose

```bash
# Clone repository
git clone https://github.com/your-username/kag-homes-nigeria.git
cd kag-homes-nigeria

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Build and run
docker-compose up -d

# Initialize database
docker-compose exec web python app.py init-db
docker-compose exec web python app.py seed-data
```

### Using Docker only

```bash
# Build image
docker build -t kag-homes .

# Run with PostgreSQL
docker run -d --name kag-homes-db \
  -e POSTGRES_DB=kag_homes \
  -e POSTGRES_USER=kag_homes_user \
  -e POSTGRES_PASSWORD=your_password \
  postgres:13

# Run application
docker run -d --name kag-homes-app \
  --link kag-homes-db:db \
  -p 5000:5000 \
  -e DATABASE_URL=postgresql://kag_homes_user:your_password@db:5432/kag_homes \
  kag-homes
```

## Environment Variables {#environment-variables}

### Required Variables

```bash
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
DATABASE_URL=your-database-url
```

### Optional Variables

```bash
# Email
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email
MAIL_PASSWORD=your-password

# Payment
PAYSTACK_SECRET_KEY=your-paystack-secret
PAYSTACK_PUBLIC_KEY=your-paystack-public
PAYMENT_ENABLED=True

# Site
SITE_NAME=KAG Homes Nigeria
SITE_URL=https://your-domain.com
COMPANY_PHONE=+234-800-123-4567
COMPANY_EMAIL=info@your-domain.com
```

## SSL Certificate Setup {#ssl-certificate}

### Let's Encrypt (Free)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Cloudflare (Recommended)

1. Add your domain to Cloudflare
2. Update nameservers
3. Enable "Full (strict)" SSL mode
4. Enable "Always Use HTTPS"

## Monitoring and Maintenance {#monitoring}

### Log Monitoring

```bash
# Application logs
sudo journalctl -u kag-homes -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Database logs
sudo tail -f /var/log/postgresql/postgresql-13-main.log
```

### Backup Strategy

```bash
# Database backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump kag_homes > /backups/kag_homes_$DATE.sql
find /backups -name "kag_homes_*.sql" -mtime +7 -delete
```

### Updates

```bash
# Update application
cd /home/kag-homes/kag-homes-nigeria
git pull origin main
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart kag-homes
```

### Health Checks

```bash
# Check application status
curl -f http://localhost:5000/health || echo "App is down"

# Check database connection
sudo -u postgres psql -c "SELECT 1;" kag_homes
```

## Troubleshooting

### Common Issues

1. **Permission denied**: Check file permissions and user ownership
2. **Database connection failed**: Verify DATABASE_URL and PostgreSQL service
3. **Static files not loading**: Check Nginx configuration and file paths
4. **SSL certificate issues**: Verify domain DNS and certificate validity

### Support

For deployment support:
- Email: support@kaghomes.ng
- Documentation: Check project README.md
- Issues: GitHub repository issues page
