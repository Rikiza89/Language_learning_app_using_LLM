# 🚀 Deployment Guide - Language Learning Platform

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Production Deployment](#production-deployment)
4. [Environment Variables](#environment-variables)
5. [Database Migration](#database-migration)

---

## Local Development

### Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Setup environment
cp .env.example .env
# Edit .env with your settings

# 3. Create database
python manage.py migrate

# 4. Create superuser
python manage.py createsuperuser

# 5. Run development server
python manage.py runserver
```

---

## Docker Deployment

### Prerequisites
- Docker installed
- Docker Compose installed

### Steps

1. **Build and start containers**

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d
```

2. **Pull Ollama model**

```bash
# Find Ollama container ID
docker ps

# Pull the model
docker exec -it <ollama_container_id> ollama pull llama3.2:3b
```

3. **Create superuser**

```bash
docker-compose exec web python manage.py createsuperuser
```

4. **Access application**

Navigate to: `http://localhost:8000`

### Docker Commands

```bash
# View logs
docker-compose logs -f web

# Stop containers
docker-compose down

# Remove volumes (CAUTION: deletes data)
docker-compose down -v

# Restart services
docker-compose restart
```

---

## Production Deployment

### Option 1: Traditional Server (Ubuntu/Debian)

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3-pip python3-venv nginx postgresql

# Create application user
sudo useradd -m -s /bin/bash langlearn
sudo su - langlearn
```

#### 2. Application Setup

```bash
# Clone repository
cd /home/langlearn
git clone <your-repo-url> app
cd app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn psycopg2-binary
```

#### 3. Database Setup (PostgreSQL)

```bash
# Create database and user
sudo -u postgres psql

CREATE DATABASE langlearn_db;
CREATE USER langlearn_user WITH PASSWORD 'your_secure_password';
ALTER ROLE langlearn_user SET client_encoding TO 'utf8';
ALTER ROLE langlearn_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE langlearn_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE langlearn_db TO langlearn_user;
\q
```

#### 4. Environment Configuration

```bash
# Create .env file
nano .env
```

Add production settings:
```env
DJANGO_SECRET_KEY=your-production-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database
DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=langlearn_db
DATABASE_USER=langlearn_user
DATABASE_PASSWORD=your_secure_password
DATABASE_HOST=localhost
DATABASE_PORT=5432

# LLM
LLM_MODE=gemini
GEMINI_API_KEY=your-gemini-api-key
```

#### 5. Django Setup

```bash
# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Create superuser
python manage.py createsuperuser
```

#### 6. Gunicorn Setup

Create `/etc/systemd/system/langlearn.service`:

```ini
[Unit]
Description=Language Learning Platform
After=network.target

[Service]
Type=notify
User=langlearn
Group=langlearn
WorkingDirectory=/home/langlearn/app
Environment="PATH=/home/langlearn/app/venv/bin"
ExecStart=/home/langlearn/app/venv/bin/gunicorn \
    --workers 4 \
    --bind unix:/home/langlearn/app/langlearn.sock \
    language_learning.wsgi:application

[Install]
WantedBy=multi-user.target
```

Start service:
```bash
sudo systemctl start langlearn
sudo systemctl enable langlearn
sudo systemctl status langlearn
```

#### 7. Nginx Setup

Create `/etc/nginx/sites-available/langlearn`:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    client_max_body_size 10M;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /home/langlearn/app/staticfiles/;
    }

    location /media/ {
        alias /home/langlearn/app/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/langlearn/app/langlearn.sock;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header Host $host;
        proxy_redirect off;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/langlearn /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 8. SSL Certificate (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

### Option 2: PaaS Deployment (Heroku)

#### 1. Create Heroku App

```bash
# Install Heroku CLI
curl https://cli-assets.heroku.com/install.sh | sh

# Login
heroku login

# Create app
heroku create your-app-name
```

#### 2. Add Buildpacks

```bash
heroku buildpacks:add --index 1 heroku/python
```

#### 3. Configure Environment

```bash
heroku config:set DJANGO_SECRET_KEY=your-secret-key
heroku config:set DEBUG=False
heroku config:set LLM_MODE=gemini
heroku config:set GEMINI_API_KEY=your-api-key
```

#### 4. Create Procfile

```
web: gunicorn language_learning.wsgi --log-file -
release: python manage.py migrate
```

#### 5. Deploy

```bash
git push heroku main
heroku run python manage.py createsuperuser
heroku open
```

---

### Option 3: Cloud Deployment (AWS EC2)

#### 1. Launch EC2 Instance
- Ubuntu Server 22.04 LTS
- t2.medium or larger
- Security groups: HTTP (80), HTTPS (443), SSH (22)

#### 2. Connect and Setup

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# Follow "Traditional Server" steps above
```

#### 3. Elastic IP
- Allocate and associate Elastic IP for permanent address

---

## Environment Variables

### Required Variables

```env
# Security
DJANGO_SECRET_KEY=          # Required: Django secret key
DEBUG=False                  # Required: Set to False in production
ALLOWED_HOSTS=              # Required: Comma-separated domain names

# LLM Configuration
LLM_MODE=                   # Required: 'ollama' or 'gemini'
GEMINI_API_KEY=             # Required if LLM_MODE=gemini
OLLAMA_URL=                 # Optional: Default http://localhost:11434

# Database (Optional - defaults to SQLite)
DATABASE_ENGINE=            # Optional: django.db.backends.postgresql
DATABASE_NAME=              # Optional: Database name
DATABASE_USER=              # Optional: Database user
DATABASE_PASSWORD=          # Optional: Database password
DATABASE_HOST=              # Optional: Database host
DATABASE_PORT=              # Optional: Database port
```

### Generate Secret Key

```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

---

## Database Migration

### Backup Database

```bash
# SQLite
cp db.sqlite3 db.sqlite3.backup

# PostgreSQL
pg_dump langlearn_db > backup.sql
```

### Restore Database

```bash
# SQLite
cp db.sqlite3.backup db.sqlite3

# PostgreSQL
psql langlearn_db < backup.sql
```

### Migration Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Show migrations
python manage.py showmigrations

# Rollback migration
python manage.py migrate learning 0001
```

---

## Monitoring & Maintenance

### Log Files

```bash
# Application logs (systemd)
sudo journalctl -u langlearn -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Performance Monitoring

```bash
# Check system resources
htop

# Check database connections
python manage.py dbshell
SELECT * FROM pg_stat_activity;

# Check disk usage
df -h
```

### Regular Maintenance

```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Clear old sessions
python manage.py clearsessions

# Optimize database (PostgreSQL)
python manage.py dbshell
VACUUM ANALYZE;
```

---

## Troubleshooting

### Issue: Static files not loading

```bash
# Collect static files again
python manage.py collectstatic --clear --noinput

# Check Nginx configuration
sudo nginx -t
```

### Issue: Permission denied

```bash
# Fix ownership
sudo chown -R langlearn:langlearn /home/langlearn/app

# Fix permissions
chmod -R 755 /home/langlearn/app
```

### Issue: Database connection error

```bash
# Test connection
python manage.py dbshell

# Check PostgreSQL status
sudo systemctl status postgresql
```

### Issue: Ollama not responding

```bash
# Check if running
curl http://localhost:11434/api/tags

# Restart Ollama
sudo systemctl restart ollama
```

---

## Security Checklist

- [ ] Set DEBUG=False in production
- [ ] Use strong DJANGO_SECRET_KEY
- [ ] Configure ALLOWED_HOSTS correctly
- [ ] Enable HTTPS with SSL certificate
- [ ] Use PostgreSQL instead of SQLite in production
- [ ] Set up firewall (UFW)
- [ ] Regular security updates
- [ ] Backup database regularly
- [ ] Secure API keys (never commit to git)
- [ ] Use environment variables for secrets

---

## Backup Strategy

### Automated Backup Script

Create `/home/langlearn/backup.sh`:

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/langlearn/backups"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
pg_dump langlearn_db > $BACKUP_DIR/db_$DATE.sql

# Backup media files
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /home/langlearn/app/media/

# Remove backups older than 30 days
find $BACKUP_DIR -type f -mtime +30 -delete

echo "Backup completed: $DATE"
```

Add to crontab:
```bash
crontab -e
# Add: 0 2 * * * /home/langlearn/backup.sh
```

---

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (Nginx, HAProxy)
- Multiple Gunicorn workers
- Redis for session storage
- Celery for async tasks

### Vertical Scaling
- Increase server resources (CPU, RAM)
- Optimize database queries
- Enable caching (Redis, Memcached)
- Use CDN for static files

---

**Production deployment complete! 🎉**