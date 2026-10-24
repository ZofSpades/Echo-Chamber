# 🚀 Echo Chamber - Deployment Guide

**Last Updated:** Phase 4 Completion  
**Target:** Production deployment with Docker, Docker Compose, and cloud options

---

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Environment Configuration](#environment-configuration)
3. [Docker Deployment](#docker-deployment)
4. [Manual Deployment](#manual-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Production Checklist](#production-checklist)
7. [Monitoring & Maintenance](#monitoring--maintenance)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Docker** (v24.0+) and **Docker Compose** (v2.20+)
- **Git** for cloning repository
- **Domain name** (for production with HTTPS)
- **SSL certificate** (Let's Encrypt recommended)

### Optional for Manual Deployment
- **Python 3.11+** with pip
- **Node.js 18+** with npm
- **Nginx** or **Apache** (reverse proxy)
- **Systemd** (for service management)

### Hardware Requirements

**Minimum:**
- 2 GB RAM
- 2 CPU cores
- 10 GB disk space
- 1 Mbps network

**Recommended:**
- 4 GB RAM
- 4 CPU cores
- 20 GB disk space
- 10 Mbps network

**For ML Models (future):**
- 8 GB RAM
- GPU with 4GB VRAM (optional, for faster inference)
- 50 GB disk space (for large models)

---

## Environment Configuration

### 1. Backend Environment Variables

Create `backend/.env`:

```bash
# Application Settings
APP_NAME="Echo Chamber"
APP_VERSION="0.4.0"
ENVIRONMENT="production"
DEBUG=false

# API Configuration
API_HOST="0.0.0.0"
API_PORT=8000
ALLOWED_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"

# Database
DATABASE_URL="sqlite:///./data/echochamber.db"
# Or PostgreSQL: "postgresql://user:password@localhost:5432/echochamber"

# AI/LLM Configuration
LLM_PROVIDER="mock"  # Options: mock, openai, anthropic, local
# OPENAI_API_KEY="sk-..."  # Uncomment for OpenAI
# ANTHROPIC_API_KEY="sk-ant-..."  # Uncomment for Anthropic

# TTS Configuration
TTS_ENGINE="gtts"  # Options: gtts, pyttsx3, coqui (future)
TTS_LANGUAGE="en"
TTS_SPEED=1.0

# ASR Configuration
ASR_ENGINE="whisper"  # Options: whisper, google
ASR_MODEL="base"  # Options: tiny, base, small, medium, large

# Audio Processing
MAX_AUDIO_SIZE_MB=10
AUDIO_SAMPLE_RATE=16000

# Security
SECRET_KEY="your-secret-key-here-change-this-in-production"
CORS_ALLOWED_ORIGINS="https://yourdomain.com"

# Logging
LOG_LEVEL="INFO"  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE="logs/echochamber.log"

# File Storage
UPLOAD_DIR="data/audio/uploads"
VOICE_DIR="data/audio/voices"
OUTPUT_DIR="data/audio/outputs"
```

### 2. Frontend Environment Variables

Create `frontend/.env.production`:

```bash
# API Configuration
VITE_API_URL=https://api.yourdomain.com
VITE_WS_URL=wss://api.yourdomain.com

# Application
VITE_APP_NAME="Echo Chamber"
VITE_APP_VERSION="0.4.0"

# Features
VITE_ENABLE_VOICE_RECORDING=true
VITE_ENABLE_DEBATES=true
VITE_MAX_UPLOAD_SIZE_MB=10
```

---

## Docker Deployment

### 1. Create Dockerfile for Backend

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directories
RUN mkdir -p data/audio/uploads data/audio/voices data/audio/outputs logs

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. Create Dockerfile for Frontend

Create `frontend/Dockerfile`:

```dockerfile
# Build stage
FROM node:18-alpine AS build

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files
COPY --from=build /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# Run nginx
CMD ["nginx", "-g", "daemon off;"]
```

### 3. Create Nginx Configuration

Create `frontend/nginx.conf`:

```nginx
server {
    listen 80;
    server_name localhost;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Compression
    gzip on;
    gzip_types text/css application/javascript application/json image/svg+xml;
    gzip_comp_level 6;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # API proxy
    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # WebSocket support
    location /ws {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 86400;
    }
    
    # SPA fallback
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

### 4. Create Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: echochamber-backend
    restart: unless-stopped
    ports:
      - "8000:8000"
    volumes:
      - ./backend/data:/app/data
      - ./backend/logs:/app/logs
      - ./backend/.env:/app/.env
    environment:
      - ENVIRONMENT=production
    networks:
      - echochamber-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    container_name: echochamber-frontend
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl:ro  # SSL certificates
    depends_on:
      - backend
    networks:
      - echochamber-network
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost/"]
      interval: 30s
      timeout: 5s
      retries: 3

networks:
  echochamber-network:
    driver: bridge

volumes:
  backend-data:
  backend-logs:
```

### 5. Deploy with Docker Compose

```bash
# Clone repository
git clone https://github.com/yourusername/echo-chamber.git
cd echo-chamber

# Configure environment
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.production
# Edit .env files with your settings

# Build and start services
docker-compose up -d

# Check logs
docker-compose logs -f

# Check status
docker-compose ps

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

---

## Manual Deployment

### 1. Backend Deployment

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y python3.11 python3-pip python3-venv ffmpeg libsndfile1

# Clone repository
git clone https://github.com/yourusername/echo-chamber.git
cd echo-chamber/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env  # Edit with your settings

# Create directories
mkdir -p data/audio/{uploads,voices,outputs} logs

# Test server
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Create systemd service
sudo nano /etc/systemd/system/echochamber-backend.service
```

**Systemd service file:**

```ini
[Unit]
Description=Echo Chamber Backend API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/echo-chamber/backend
Environment="PATH=/opt/echo-chamber/backend/venv/bin"
ExecStart=/opt/echo-chamber/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable echochamber-backend
sudo systemctl start echochamber-backend
sudo systemctl status echochamber-backend
```

### 2. Frontend Deployment

```bash
# Install Node.js (if not installed)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Navigate to frontend
cd ../frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.production
nano .env.production  # Edit with your settings

# Build for production
npm run build

# Copy to web server
sudo cp -r dist/* /var/www/echochamber/

# Configure Nginx
sudo nano /etc/nginx/sites-available/echochamber
```

**Nginx configuration:**

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    root /var/www/echochamber;
    index index.html;
    
    # Compression
    gzip on;
    gzip_types text/css application/javascript application/json image/svg+xml;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    # Static files cache
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # API proxy
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # WebSocket
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_read_timeout 86400;
    }
    
    # SPA fallback
    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/echochamber /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3. SSL Certificate (Let's Encrypt)

```bash
# Install certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already configured by certbot)
sudo certbot renew --dry-run
```

---

## Cloud Deployment

### AWS (EC2 + RDS)

**1. Launch EC2 Instance:**
- AMI: Ubuntu 22.04 LTS
- Instance Type: t3.medium (2 vCPU, 4 GB RAM)
- Security Group: Allow 22 (SSH), 80 (HTTP), 443 (HTTPS)

**2. Install Docker:**
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo systemctl enable docker
sudo usermod -aG docker ubuntu
```

**3. Deploy:**
```bash
git clone your-repo
cd echo-chamber
docker-compose up -d
```

### Google Cloud Platform (Cloud Run)

**1. Build and push images:**
```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/echochamber-backend backend/
gcloud builds submit --tag gcr.io/PROJECT_ID/echochamber-frontend frontend/
```

**2. Deploy to Cloud Run:**
```bash
gcloud run deploy echochamber-backend \
  --image gcr.io/PROJECT_ID/echochamber-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

gcloud run deploy echochamber-frontend \
  --image gcr.io/PROJECT_ID/echochamber-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### DigitalOcean (App Platform)

**1. Create app.yaml:**
```yaml
name: echochamber
services:
  - name: backend
    github:
      repo: yourusername/echo-chamber
      branch: main
      deploy_on_push: true
    source_dir: /backend
    dockerfile_path: Dockerfile
    http_port: 8000
    instance_count: 1
    instance_size_slug: basic-xs
    
  - name: frontend
    github:
      repo: yourusername/echo-chamber
      branch: main
      deploy_on_push: true
    source_dir: /frontend
    dockerfile_path: Dockerfile
    http_port: 80
    instance_count: 1
    instance_size_slug: basic-xs
    routes:
      - path: /
```

**2. Deploy:**
```bash
doctl apps create --spec app.yaml
```

---

## Production Checklist

### Security
- [ ] Change default SECRET_KEY in .env
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure CORS with specific origins (not *)
- [ ] Set up firewall (UFW, AWS Security Groups, etc.)
- [ ] Disable DEBUG mode
- [ ] Set secure password for database (if using PostgreSQL)
- [ ] Enable rate limiting
- [ ] Set up API authentication (if needed)

### Performance
- [ ] Enable gzip compression
- [ ] Configure static file caching
- [ ] Set up CDN for static assets (optional)
- [ ] Optimize database queries
- [ ] Enable HTTP/2
- [ ] Configure connection pooling

### Monitoring
- [ ] Set up application logging
- [ ] Configure error tracking (Sentry, etc.)
- [ ] Set up uptime monitoring
- [ ] Configure performance monitoring
- [ ] Set up disk usage alerts
- [ ] Monitor API rate limits

### Backup
- [ ] Configure database backups
- [ ] Back up uploaded voice samples
- [ ] Back up environment configuration
- [ ] Test restore procedures
- [ ] Set up automated backup schedule

### Documentation
- [ ] Document deployment process
- [ ] Create runbook for common issues
- [ ] Document API endpoints
- [ ] Create user guide
- [ ] Document environment variables

---

## Monitoring & Maintenance

### Health Check Endpoints

**Backend:**
```bash
curl http://localhost:8000/health
# Response: {"status": "healthy"}
```

**Frontend:**
```bash
curl http://localhost/
# Response: 200 OK with HTML
```

### View Logs

**Docker:**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Systemd:**
```bash
sudo journalctl -u echochamber-backend -f
```

### Database Backup

```bash
# SQLite
cp backend/data/echochamber.db backup/echochamber_$(date +%Y%m%d).db

# PostgreSQL
pg_dump echochamber > backup/echochamber_$(date +%Y%m%d).sql
```

### Update Deployment

```bash
# Docker
git pull
docker-compose down
docker-compose up -d --build

# Manual
git pull
cd backend && source venv/bin/activate && pip install -r requirements.txt
cd ../frontend && npm install && npm run build
sudo systemctl restart echochamber-backend
sudo cp -r frontend/dist/* /var/www/echochamber/
```

---

## Troubleshooting

### Backend Won't Start

**Check logs:**
```bash
docker-compose logs backend
# or
sudo journalctl -u echochamber-backend
```

**Common issues:**
- Port 8000 already in use
- Missing environment variables
- Database connection failed
- Python dependencies not installed

### Frontend Shows Blank Page

**Check:**
- Browser console (F12) for errors
- Nginx error logs: `sudo tail -f /var/log/nginx/error.log`
- API URL in .env.production is correct
- Backend is running and accessible

### WebSocket Connection Failed

**Check:**
- Nginx WebSocket configuration
- Backend WebSocket endpoint is running
- Firewall allows WebSocket connections
- CORS settings allow WebSocket origin

### High Memory Usage

**Check:**
- Number of concurrent connections
- ML models loaded in memory
- Database query efficiency
- Memory leaks in application code

**Solutions:**
- Increase server resources
- Optimize model loading
- Add connection limits
- Enable request queueing

### Database Locked (SQLite)

**SQLite is not recommended for high-traffic production.**

**Solution:**
- Migrate to PostgreSQL or MySQL
- Add connection pooling
- Reduce concurrent writes

---

## Support & Resources

**Documentation:**
- [README.md](../README.md) - Project overview
- [HOW_TO_TEST.md](HOW_TO_TEST.md) - Testing guide
- [FEATURE_STATUS.md](FEATURE_STATUS.md) - Feature status

**External Resources:**
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Vite Production Build](https://vitejs.dev/guide/build.html)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)

**Community:**
- GitHub Issues
- Discussions
- Discord (if available)

---

**Last Updated:** Phase 4 Completion  
**Deployment Status:** ✅ Ready for production  
**Security:** ✅ HTTPS, security headers, CORS configured  
**Performance:** ✅ Optimized bundle, caching enabled  
**Monitoring:** ⚠️ Set up according to your needs

🚀 **Happy Deploying!**
