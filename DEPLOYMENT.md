# Deployment Guide

Production deployment checklist and configuration for Arena Connect.

## Pre-Deployment Checklist

### Security
- [ ] Generate secure `SECRET_KEY` in `.env`
- [ ] Set `FLASK_ENV=production` and `FLASK_DEBUG=False`
- [ ] Obtain SSL/TLS certificates (Let's Encrypt recommended)
- [ ] Configure firewall rules (allow 80, 443; block 5000)
- [ ] Implement rate limiting
- [ ] Add API authentication
- [ ] Enable CSRF protection
- [ ] Review CORS origins (remove localhost)

### Configuration
- [ ] Update ggLeap API key for production
- [ ] Configure production logging level (`LOG_LEVEL=WARNING`)
- [ ] Set proper `FRONTEND_URL` in backend `.env`
- [ ] Update Google Calendar embed URL
- [ ] Configure external links (Buy Time, Make Reservation)

### Testing
- [ ] Run full integration tests
- [ ] Load test backend endpoints
- [ ] Test on production-like environment
- [ ] Verify ggLeap API connectivity
- [ ] Check error handling and logging

---

## Deployment Options

### Option 1: Traditional Server (VPS/Dedicated)

#### Requirements
- Ubuntu 20.04+ or similar Linux distribution
- 2GB+ RAM, 20GB+ storage
- Python 3.8+, Node.js 16+
- Nginx or Apache web server

#### Backend Setup

1. **Install Dependencies**:
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx
```

2. **Deploy Backend**:
```bash
# Create application directory
sudo mkdir -p /var/www/arena-connect
sudo chown $USER:$USER /var/www/arena-connect
cd /var/www/arena-connect

# Upload code (git clone or scp)
git clone <your-repo-url> .
cd backend

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt gunicorn

# Configure environment
cp .env.example .env
nano .env  # Edit with production values
```

3. **Create Systemd Service** (`/etc/systemd/system/arena-backend.service`):
```ini
[Unit]
Description=Arena Connect Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/arena-connect/backend
Environment="PATH=/var/www/arena-connect/backend/venv/bin"
ExecStart=/var/www/arena-connect/backend/venv/bin/gunicorn \
    --workers 4 \
    --bind 127.0.0.1:5000 \
    --timeout 120 \
    --log-level warning \
    app:app

Restart=always

[Install]
WantedBy=multi-user.target
```

4. **Start Backend**:
```bash
sudo systemctl daemon-reload
sudo systemctl enable arena-backend
sudo systemctl start arena-backend
sudo systemctl status arena-backend
```

#### Frontend Setup

1. **Build Frontend**:
```bash
cd /var/www/arena-connect/arena-connect
npm install
npm run build
# Output: dist/
```

2. **Configure Nginx** (`/etc/nginx/sites-available/arena-connect`):
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # Frontend (static files)
    root /var/www/arena-connect/arena-connect/dist;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Backend API (reverse proxy)
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 120s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
    }
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' https://calendar.google.com https://api.ggleap.com; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'unsafe-eval';" always;
    
    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 10240;
    gzip_proxied expired no-cache no-store private auth;
    gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/json;
}
```

3. **Enable Site**:
```bash
sudo ln -s /etc/nginx/sites-available/arena-connect /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl reload nginx
```

4. **Obtain SSL Certificate**:
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

### Option 2: Docker (Recommended)

#### Dockerfile (Backend)
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY backend/ .

EXPOSE 5000

CMD ["gunicorn", "--workers", "4", "--bind", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

#### Dockerfile (Frontend)
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY arena-connect/package*.json ./
RUN npm ci

COPY arena-connect/ .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    environment:
      - GGLEAP_API_KEY=${GGLEAP_API_KEY}
      - GGLEAP_API_URL=https://api.ggleap.com/beta
      - FLASK_ENV=production
      - FLASK_DEBUG=False
      - LOG_LEVEL=WARNING
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    networks:
      - arena-net

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    restart: unless-stopped
    networks:
      - arena-net

networks:
  arena-net:
    driver: bridge
```

#### Deploy with Docker
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

### Option 3: Cloud Platforms

#### AWS (Elastic Beanstalk + S3)

**Backend**:
1. Create Elastic Beanstalk Python environment
2. Upload backend as ZIP (include `requirements.txt`)
3. Configure environment variables in EB console
4. Set instance type (t3.small minimum)

**Frontend**:
1. Build: `npm run build`
2. Upload `dist/` to S3 bucket
3. Enable static website hosting
4. Configure CloudFront for CDN
5. Update API URLs in frontend to EB endpoint

#### Heroku

**Backend**:
```bash
cd backend
heroku create arena-connect-backend
heroku config:set GGLEAP_API_KEY=xxx
git push heroku main
```

**Frontend**:
- Deploy to Netlify, Vercel, or Cloudflare Pages
- Connect GitHub repo
- Set build command: `npm run build`
- Set publish directory: `dist/`
- Add environment variable for backend URL

#### Azure

**Backend**: Deploy to Azure App Service (Python)  
**Frontend**: Deploy to Azure Static Web Apps

---

## Environment Variables (Production)

### Backend `.env`
```env
# Flask
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# Frontend (update with production domain)
FRONTEND_URL=https://your-domain.com

# ggLeap
GGLEAP_API_URL=https://api.ggleap.com/beta
GGLEAP_API_KEY=<production-key>

# Logging
LOG_LEVEL=WARNING
LOG_FILE=/var/log/arena-connect/app.log

# Security
SECRET_KEY=<generate-secure-random-string>
```

### Frontend Build Environment
Update API URLs in `arena-connect/src/pages/Home.tsx` and `arena-connect/src/pages/Reservations.tsx`:
```typescript
// Replace:
const API_BASE = 'http://localhost:5000';
// With:
const API_BASE = 'https://your-domain.com';
```

Or use environment variables with Vite:
```typescript
const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:5000';
```

---

## Monitoring & Maintenance

### Log Rotation (Logrotate)
Create `/etc/logrotate.d/arena-connect`:
```
/var/log/arena-connect/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload arena-backend > /dev/null 2>&1 || true
    endscript
}
```

### Monitoring Setup

**1. Health Check Endpoint**:
```bash
# Add to cron (every 5 minutes)
*/5 * * * * curl -f https://your-domain.com/api/health || systemctl restart arena-backend
```

**2. Application Monitoring**:
- Use New Relic, Datadog, or Sentry
- Monitor ggLeap API response times
- Track error rates
- Set up alerts for downtime

**3. Server Monitoring**:
- Use Prometheus + Grafana
- Monitor CPU, memory, disk usage
- Track HTTP response times
- Monitor SSL certificate expiry

### Backup Strategy

**Backend**:
- Configuration files (`/var/www/arena-connect/backend/.env`)
- Logs (optional, for debugging)

**Frontend**:
- Static files are built from source (no backup needed)

**Database**: N/A (stateless application)

---

## Rollback Procedure

### Quick Rollback
```bash
# Backend
cd /var/www/arena-connect
git checkout <previous-commit>
cd backend
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart arena-backend

# Frontend
cd /var/www/arena-connect/arena-connect
npm run build
sudo cp -r dist/* /var/www/arena-connect/arena-connect/dist/
```

### Docker Rollback
```bash
# Use previous image tag
docker-compose pull <previous-tag>
docker-compose up -d
```

---

## Performance Optimization

### Backend
- Use Gunicorn with 4-8 workers (2 * CPU cores)
- Enable gzip compression in Nginx
- Implement Redis caching for machine status (30s TTL)
- Connection pooling for ggLeap API

### Frontend
- Enable gzip/brotli compression
- Serve via CDN (CloudFlare, CloudFront)
- Lazy load images
- Code splitting (already handled by Vite)

### Database (Future)
- If adding PostgreSQL, use connection pooling
- Index frequently queried fields
- Regular VACUUM and ANALYZE

---

## Security Hardening

### Firewall (UFW)
```bash
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

### Fail2Ban
```bash
sudo apt install fail2ban
# Configure to ban IPs with >5 failed requests/minute
```

### Regular Updates
```bash
# System packages
sudo apt update && sudo apt upgrade

# Python dependencies
pip list --outdated
pip install -r requirements.txt --upgrade

# Node packages
npm outdated
npm update
```

---

## Troubleshooting

### Backend Won't Start
```bash
# Check logs
sudo journalctl -u arena-backend -n 50

# Check process
ps aux | grep gunicorn

# Test manually
cd /var/www/arena-connect/backend
source venv/bin/activate
python app.py
```

### High Response Times
- Check ggLeap API status
- Review `ggleap.log` for slow endpoints
- Consider implementing caching

### SSL Certificate Issues
```bash
# Renew certificate
sudo certbot renew

# Check expiry
sudo certbot certificates
```

---

## Cost Estimation

### Traditional VPS
- **DigitalOcean/Linode**: $12-24/month (2GB RAM droplet)
- **Domain**: $10-15/year
- **SSL**: Free (Let's Encrypt)
- **Total**: ~$150-300/year

### Cloud (AWS)
- **EC2 t3.small**: ~$15/month
- **S3 + CloudFront**: ~$5/month
- **Route53**: ~$1/month
- **Total**: ~$250/year

### Heroku
- **Backend**: $7/month (Basic dyno)
- **Frontend**: Free (Netlify/Vercel)
- **Total**: ~$84/year

---

## Support Contacts

- **ggLeap Support**: https://admin.ggleap.com/support
- **Hosting Provider**: Contact your VPS/cloud provider
- **Emergency Contact**: [Add on-call engineer contact]

