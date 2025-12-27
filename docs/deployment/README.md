# OBE Attainment Analysis System - Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying the OBE Attainment Analysis System in various environments, from development to production.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start with Docker](#quick-start-with-docker)
3. [Production Deployment](#production-deployment)
4. [Manual Installation](#manual-installation)
5. [Configuration](#configuration)
6. [Database Setup](#database-setup)
7. [Security Hardening](#security-hardening)
8. [Monitoring & Logging](#monitoring--logging)
9. [Backup & Recovery](#backup--recovery)
10. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8+ GB |
| Storage | 20 GB | 50+ GB SSD |
| OS | Ubuntu 20.04 / CentOS 8 | Ubuntu 22.04 LTS |

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.11+ | Backend runtime |
| Node.js | 18+ | Frontend build |
| PostgreSQL | 15+ | Primary database |
| Redis | 7+ | Cache & queue |
| Docker | 24+ | Containerization |
| Nginx | 1.24+ | Reverse proxy |

---

## Quick Start with Docker

### 1. Clone Repository

```bash
git clone https://github.com/your-org/obe-attainment-analysis.git
cd obe-attainment-analysis
```

### 2. Configure Environment

```bash
# Copy example configuration
cp .env.example .env

# Edit configuration
nano .env
```

**Essential Configuration:**

```bash
# Database
POSTGRES_PASSWORD=your_secure_password_here
DATABASE_URL=postgresql+asyncpg://obe_user:your_secure_password_here@db:5432/obe_db

# Security - MUST CHANGE IN PRODUCTION
SECRET_KEY=generate-a-32-character-random-string-here
JWT_SECRET_KEY=generate-another-32-character-random-string

# Redis
REDIS_URL=redis://redis:6379/0

# LLM (Optional)
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
```

### 3. Start Services

```bash
# Build and start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Seed sample data (optional)
docker-compose exec backend python -m app.scripts.seed_data
```

### 5. Access Application

- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Database Admin**: http://localhost:8080

---

## Production Deployment

### Architecture Overview

```
                    ┌─────────────────────┐
                    │   Load Balancer     │
                    │   (AWS ALB/Nginx)   │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │   Nginx     │  │   Nginx     │  │   Nginx     │
       │  (Static)   │  │  (Static)   │  │  (Static)   │
       └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │  FastAPI    │  │  FastAPI    │  │  FastAPI    │
       │  Backend    │  │  Backend    │  │  Backend    │
       └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
              │                │                │
              └────────────────┼────────────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │ PostgreSQL  │  │    Redis    │  │   MinIO     │
       │  Primary    │  │   Cluster   │  │   Storage   │
       └─────────────┘  └─────────────┘  └─────────────┘
```

### Docker Swarm Deployment

```bash
# Initialize swarm
docker swarm init

# Create secrets
echo "your-db-password" | docker secret create postgres_password -
echo "your-jwt-secret" | docker secret create jwt_secret -

# Deploy stack
docker stack deploy -c docker-compose.prod.yml obe-system
```

### Kubernetes Deployment

```yaml
# kubernetes/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: obe-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: obe-backend
  template:
    metadata:
      labels:
        app: obe-backend
    spec:
      containers:
      - name: backend
        image: obe-analysis/backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - secretRef:
            name: obe-secrets
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

### SSL/TLS Configuration

```nginx
# /etc/nginx/sites-available/obe-analysis
server {
    listen 80;
    server_name obe.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name obe.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/obe.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/obe.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Frontend
    location / {
        root /var/www/obe-frontend;
        try_files $uri $uri/ /index.html;
        expires 1d;
        add_header Cache-Control "public, immutable";
    }

    # API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Manual Installation

### Backend Installation

```bash
# Create system user
sudo useradd -m -s /bin/bash obe

# Clone repository
sudo -u obe git clone https://github.com/your-org/obe-attainment-analysis.git /opt/obe
cd /opt/obe/backend

# Create virtual environment
sudo -u obe python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
nano .env

# Run migrations
alembic upgrade head
```

### Systemd Service

```ini
# /etc/systemd/system/obe-backend.service
[Unit]
Description=OBE Analysis Backend
After=network.target postgresql.service redis.service

[Service]
User=obe
Group=obe
WorkingDirectory=/opt/obe/backend
Environment="PATH=/opt/obe/backend/venv/bin"
ExecStart=/opt/obe/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable obe-backend
sudo systemctl start obe-backend
```

### Frontend Build

```bash
cd /opt/obe/frontend

# Install dependencies
npm ci

# Build for production
npm run build

# Copy to web server
sudo cp -r dist/* /var/www/obe-frontend/
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Required |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `SECRET_KEY` | Application secret key | Required |
| `JWT_SECRET_KEY` | JWT signing key | Required |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration | 30 |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `OPENAI_API_KEY` | OpenAI API key | Optional |
| `ANTHROPIC_API_KEY` | Anthropic API key | Optional |

### OBE-Specific Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `OBE_DEFAULT_THRESHOLD` | Default passing threshold | 60.0 |
| `OBE_EXCELLENT_THRESHOLD` | Excellent level threshold | 80.0 |
| `OBE_GOOD_THRESHOLD` | Good level threshold | 70.0 |
| `OBE_SATISFACTORY_THRESHOLD` | Satisfactory threshold | 60.0 |
| `OBE_DEFAULT_CALCULATION_METHOD` | Default calculation method | `weighted_direct` |

---

## Database Setup

### PostgreSQL Configuration

```sql
-- Create database and user
CREATE USER obe_user WITH PASSWORD 'secure_password';
CREATE DATABASE obe_db OWNER obe_user;
GRANT ALL PRIVILEGES ON DATABASE obe_db TO obe_user;

-- Enable extensions
\c obe_db
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
```

### Connection Pooling (PgBouncer)

```ini
# /etc/pgbouncer/pgbouncer.ini
[databases]
obe_db = host=localhost port=5432 dbname=obe_db

[pgbouncer]
listen_addr = 127.0.0.1
listen_port = 6432
auth_type = scram-sha-256
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 20
```

---

## Security Hardening

### Checklist

- [ ] Change all default passwords
- [ ] Generate strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Configure firewall (ufw/iptables)
- [ ] Set up fail2ban for SSH
- [ ] Enable database SSL connections
- [ ] Configure rate limiting
- [ ] Set up WAF (Web Application Firewall)
- [ ] Regular security updates

### Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (redirect to HTTPS)
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

---

## Monitoring & Logging

### Prometheus Metrics

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'obe-backend'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: /metrics
```

### Log Configuration

```python
# logging configuration
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "detailed": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        }
    },
    "handlers": {
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "/var/log/obe/app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
            "formatter": "detailed"
        }
    },
    "root": {
        "level": "INFO",
        "handlers": ["file"]
    }
}
```

---

## Backup & Recovery

### Database Backup

```bash
#!/bin/bash
# /opt/obe/scripts/backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/var/backups/obe
mkdir -p $BACKUP_DIR

# Database backup
pg_dump -h localhost -U obe_user -Fc obe_db > $BACKUP_DIR/db_$DATE.dump

# Compress and encrypt
gpg --symmetric --cipher-algo AES256 $BACKUP_DIR/db_$DATE.dump

# Upload to S3
aws s3 cp $BACKUP_DIR/db_$DATE.dump.gpg s3://your-backup-bucket/obe/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -type f -mtime +30 -delete
```

### Cron Schedule

```cron
# Daily backup at 2 AM
0 2 * * * /opt/obe/scripts/backup.sh >> /var/log/obe/backup.log 2>&1
```

### Recovery Procedure

```bash
# Restore from backup
gpg --decrypt backup.dump.gpg > backup.dump
pg_restore -h localhost -U obe_user -d obe_db -c backup.dump
```

---

## Troubleshooting

### Common Issues

#### Database Connection Failed

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Test connection
psql -h localhost -U obe_user -d obe_db

# Check logs
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

#### Backend Not Starting

```bash
# Check service status
sudo systemctl status obe-backend

# View logs
sudo journalctl -u obe-backend -f

# Check port availability
sudo netstat -tlpn | grep 8000
```

#### Frontend Build Fails

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
npm run build
```

#### Redis Connection Issues

```bash
# Check Redis status
sudo systemctl status redis

# Test connection
redis-cli ping
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database connectivity
curl http://localhost:8000/api/v1/health/db

# Redis connectivity
curl http://localhost:8000/api/v1/health/redis
```

---

## Support

For deployment assistance:
- **Email**: support@your-org.edu
- **Documentation**: https://docs.obe-analysis.com
- **Issues**: https://github.com/your-org/obe-attainment-analysis/issues
