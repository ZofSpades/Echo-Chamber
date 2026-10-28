# Deployment Guide

This guide covers deploying Echo Chamber to production environments.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Production Setup](#production-setup)
- [Deployment Options](#deployment-options)
- [Environment Configuration](#environment-configuration)
- [Monitoring & Logging](#monitoring--logging)
- [Security Considerations](#security-considerations)

## Prerequisites

- Python 3.9+
- Node.js 18+
- Domain name (optional, for HTTPS)
- SSL certificate (recommended for production)
- Cloud hosting account (if deploying to cloud)

## Production Setup

### 1. Backend Production Configuration

```bash
# Install production dependencies
cd backend
pip install -r requirements.txt
pip install gunicorn  # Production WSGI server

# Set production environment variables
cp .env.example .env
# Edit .env with production values
```

**Production `.env` configuration:**
```env
# Environment
ENVIRONMENT=production

# API Keys (required for real AI)
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...

# CORS (set to your frontend domain)
CORS_ORIGINS=["https://yourdomain.com"]

# Voice Settings
VOICE_ENGINE=elevenlabs  # or coqui
ELEVENLABS_API_KEY=your_key_here

# Server Settings
HOST=0.0.0.0
PORT=8000
```

### 2. Frontend Production Build

```bash
cd frontend
npm install
npm run build
```

This creates an optimized production build in `frontend/dist/`.

### 3. Run Backend with Gunicorn

```bash
cd backend
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

## Deployment Options

### Option 1: Traditional VPS (DigitalOcean, AWS EC2, etc.)

**Setup:**
1. SSH into your server
2. Install dependencies (Python, Node.js, Nginx)
3. Clone repository
4. Build frontend
5. Configure Nginx as reverse proxy
6. Set up systemd service for backend
7. Configure SSL with Let's Encrypt

**Nginx configuration:**
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # WebSocket
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**Systemd service (`/etc/systemd/system/echo-chamber.service`):**
```ini
[Unit]
Description=Echo Chamber Backend
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable echo-chamber
sudo systemctl start echo-chamber
```

### Option 2: Docker Deployment

**Backend Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY . .

EXPOSE 8000

CMD ["gunicorn", "app.main:app", \
     "--workers", "4", \
     "--worker-class", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000"]
```

**Frontend Dockerfile:**
```dockerfile
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - CORS_ORIGINS=["http://localhost"]
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped
```

Deploy:
```bash
docker-compose up -d
```

### Option 3: Cloud Platforms

#### Vercel (Frontend)
```bash
cd frontend
npm install -g vercel
vercel --prod
```

Configure environment variables in Vercel dashboard.

#### Railway / Render (Backend)
1. Connect GitHub repository
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT`
4. Add environment variables
5. Deploy

#### AWS Lambda (Serverless)
Use Mangum adapter for FastAPI on Lambda:
```bash
pip install mangum
```

## Environment Configuration

### Required Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ENVIRONMENT` | No | Set to `production` |
| `OPENAI_API_KEY` | Yes* | OpenAI API key for GPT models |
| `ANTHROPIC_API_KEY` | Yes* | Anthropic API key for Claude |
| `CORS_ORIGINS` | Yes | Allowed frontend origins |

*At least one AI provider key required for real AI responses.

### Optional Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VOICE_ENGINE` | `mock` | Voice provider: `elevenlabs`, `coqui`, or `mock` |
| `ELEVENLABS_API_KEY` | - | ElevenLabs API key |
| `HOST` | `0.0.0.0` | Backend host |
| `PORT` | `8000` | Backend port |

## Monitoring & Logging

### Application Logs

**View logs (systemd):**
```bash
sudo journalctl -u echo-chamber -f
```

**View logs (Docker):**
```bash
docker-compose logs -f backend
```

### Health Check Endpoint

Backend provides health check at:
```
GET /api/health
```

Returns:
```json
{
  "status": "healthy",
  "ai_provider": "openai",
  "voice_provider": "elevenlabs"
}
```

### Monitoring Tools

Recommended monitoring solutions:
- **Application Performance:** New Relic, Datadog, Sentry
- **Server Monitoring:** Prometheus + Grafana
- **Uptime Monitoring:** UptimeRobot, Pingdom
- **Log Management:** Papertrail, Loggly, CloudWatch

## Security Considerations

### 1. API Keys
- Never commit API keys to version control
- Use environment variables or secret management services
- Rotate keys regularly
- Use least-privilege API keys when possible

### 2. CORS Configuration
```python
# Production: Specific origins only
CORS_ORIGINS=["https://yourdomain.com"]

# Never use in production:
CORS_ORIGINS=["*"]  # ❌ Insecure
```

### 3. HTTPS
- Always use HTTPS in production
- Obtain SSL certificate from Let's Encrypt (free)
- Configure HSTS headers

### 4. Rate Limiting
Consider adding rate limiting to prevent abuse:
```bash
pip install slowapi
```

### 5. Input Validation
- Backend validates all user inputs
- Sanitizes file uploads (voice samples)
- Limits message lengths

### 6. WebSocket Security
- Implement authentication for WebSocket connections
- Validate all incoming messages
- Set connection timeouts

## Performance Optimization

### Backend
- Use multiple Gunicorn workers (CPU cores × 2 + 1)
- Enable HTTP/2 in Nginx
- Implement caching for voice responses
- Use connection pooling for AI APIs

### Frontend
- Enable gzip compression in Nginx
- Set proper cache headers for static assets
- Use CDN for static files
- Lazy load components

### Database (if added)
- Use connection pooling
- Implement query caching
- Regular backups

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (Nginx, AWS ALB, Cloudflare)
- Deploy multiple backend instances
- Share state via Redis or database

### Vertical Scaling
- Increase server resources
- Optimize worker count
- Use faster AI API tiers

## Backup & Recovery

### Configuration Backup
- Store `.env` securely (password manager, AWS Secrets Manager)
- Document all configuration changes

### Application Backup
- Keep Git repository up to date
- Tag production releases
- Maintain rollback procedure

### Disaster Recovery
1. Keep deployment scripts in repository
2. Document recovery procedure
3. Test recovery process regularly
4. Maintain off-site backups

## Troubleshooting

### Backend won't start
- Check logs: `journalctl -u echo-chamber -f`
- Verify environment variables are set
- Check port availability: `lsof -i :8000`

### CORS errors
- Verify `CORS_ORIGINS` includes frontend URL
- Check protocol (http vs https)
- Ensure no trailing slashes

### AI responses not working
- Verify API keys are set correctly
- Check API key quotas and billing
- Review backend logs for errors

### WebSocket connection fails
- Check Nginx WebSocket configuration
- Verify firewall allows WebSocket
- Test with `wscat -c ws://your-domain/ws/...`

## Post-Deployment Checklist

- [ ] SSL certificate configured
- [ ] Environment variables set
- [ ] API keys valid and funded
- [ ] CORS configured correctly
- [ ] Health check endpoint responding
- [ ] Frontend loads and connects to backend
- [ ] Test conversation flow
- [ ] Voice generation working
- [ ] Monitoring configured
- [ ] Backups configured
- [ ] Rate limiting enabled
- [ ] Error tracking configured
- [ ] Documentation updated

## Support & Maintenance

### Regular Maintenance
- Monitor API usage and costs
- Review logs for errors
- Update dependencies monthly
- Test backup restoration
- Review security advisories

### Updates
```bash
# Backend dependencies
cd backend
pip install --upgrade -r requirements.txt

# Frontend dependencies
cd frontend
npm update
npm audit fix

# Rebuild and redeploy
npm run build
sudo systemctl restart echo-chamber
```

---

For development setup, see [SETUP.md](./SETUP.md)  
For testing procedures, see [TESTING.md](./TESTING.md)
