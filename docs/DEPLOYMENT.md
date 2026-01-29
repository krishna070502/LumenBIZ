# LumenBiz Deployment Guide

> Production deployment for the LumenBiz platform.

---

## 📋 Prerequisites

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 2 cores | 4 cores |
| RAM | 4 GB | 8 GB |
| Storage | 20 GB SSD | 50 GB SSD |
| PostgreSQL | 14+ | 16 |
| Redis | 6+ | 7 |
| Python | 3.11 | 3.12 |
| Node.js | 18 | 20 LTS |

---

## 🔧 Environment Configuration

### Backend (.env)

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/lumenbiz

# Redis (optional)
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Security
SECRET_KEY=your-256-bit-secret-key
JWT_SECRET_KEY=your-jwt-secret

# LLM Providers (at least one required)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...

# Search (optional)
SEARXNG_URL=http://localhost:8080
SEARXNG_ENABLED=true

# Rate Limiting
RATE_LIMIT_ENABLED=true
```

### Frontend (.env.local)

```bash
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

---

## 🚀 Deployment Options

### Option 1: Docker Compose (Recommended)

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: lumenbiz
      POSTGRES_USER: lumenbiz
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "lumenbiz"]
      interval: 5s

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]

  backend:
    build: ./backend
    environment:
      - DATABASE_URL=postgresql+asyncpg://lumenbiz:${DB_PASSWORD}@postgres:5432/lumenbiz
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    ports:
      - "8000:8000"
    command: >
      sh -c "alembic upgrade head && 
             uvicorn app.main:app --host 0.0.0.0 --port 8000"

  celery:
    build: ./backend
    environment:
      - DATABASE_URL=postgresql+asyncpg://lumenbiz:${DB_PASSWORD}@postgres:5432/lumenbiz
      - CELERY_BROKER_URL=redis://redis:6379/1
    depends_on:
      - backend
    command: celery -A app.core.tasks worker --loglevel=info

  frontend:
    build: ./frontend
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  postgres_data:
  redis_data:
```

```bash
# Deploy
docker-compose up -d

# View logs
docker-compose logs -f

# Scale workers
docker-compose up -d --scale celery=3
```

---

### Option 2: Kubernetes

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: lumenbiz-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: lumenbiz-backend
  template:
    spec:
      containers:
      - name: backend
        image: lumenbiz/backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - secretRef:
            name: lumenbiz-secrets
        readinessProbe:
          httpGet:
            path: /health/ready
            port: 8000
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
---
apiVersion: v1
kind: Service
metadata:
  name: lumenbiz-backend
spec:
  selector:
    app: lumenbiz-backend
  ports:
  - port: 8000
```

---

### Option 3: Cloud Platforms

#### AWS ECS + RDS + ElastiCache

```bash
# Create ECR repositories
aws ecr create-repository --repository-name lumenbiz/backend
aws ecr create-repository --repository-name lumenbiz/frontend

# Push images
docker tag lumenbiz-backend:latest <account>.dkr.ecr.<region>.amazonaws.com/lumenbiz/backend
docker push <account>.dkr.ecr.<region>.amazonaws.com/lumenbiz/backend
```

#### Railway / Render

Both platforms support direct GitHub deployment:

1. Connect your repository
2. Set environment variables
3. Deploy with one click

---

## 🔒 Security Checklist

- [ ] Use strong `SECRET_KEY` (256-bit random)
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Set `CORS_ORIGINS` to specific domains
- [ ] Enable rate limiting in production
- [ ] Use connection pooling for database
- [ ] Rotate API keys regularly
- [ ] Enable logging and monitoring
- [ ] Set up automated backups

---

## 📊 Monitoring Setup

### Prometheus

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'lumenbiz'
    static_configs:
      - targets: ['backend:8000']
    metrics_path: '/metrics'
```

### Grafana Dashboard

Import dashboard ID: `<your-dashboard-id>` or create custom:

**Key Metrics:**
- `http_requests_total` - Request count
- `http_request_duration_seconds` - Latency
- `llm_calls_total` - AI API calls
- `llm_cost_total` - AI spend
- `active_sessions` - User sessions

---

## 🔄 Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

## 📦 Backup & Recovery

### Database Backup

```bash
# Backup
pg_dump -h localhost -U lumenbiz -d lumenbiz > backup_$(date +%Y%m%d).sql

# Restore
psql -h localhost -U lumenbiz -d lumenbiz < backup_20240129.sql
```

### Automated Backups (cron)

```bash
# Daily at 2 AM
0 2 * * * pg_dump -h localhost -U lumenbiz lumenbiz | gzip > /backups/db_$(date +\%Y\%m\%d).sql.gz
```

---

## 🐛 Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Database connection refused | Check `DATABASE_URL`, ensure PostgreSQL is running |
| Redis connection failed | Verify Redis URL, falls back to in-memory |
| Rate limit errors | Increase limits or check Redis connection |
| 502 Bad Gateway | Check backend health, increase timeout |
| SSE disconnects | Ensure proxy supports chunked transfer |

### Health Check Commands

```bash
# Backend health
curl http://localhost:8000/health

# Database check
curl http://localhost:8000/health/ready

# Metrics
curl http://localhost:8000/metrics
```

---

## 📈 Scaling Guidelines

| Users | Backend Replicas | Celery Workers | Database |
|-------|------------------|----------------|----------|
| < 100 | 1 | 1 | Single |
| 100-1K | 2-3 | 2-4 | Single + Read Replica |
| 1K-10K | 4-8 | 4-8 | Clustered |
| > 10K | Auto-scale | Auto-scale | Managed (RDS, Cloud SQL) |

---

## 📝 CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Build and push
        run: |
          docker build -t lumenbiz-backend ./backend
          docker push ${{ secrets.REGISTRY }}/lumenbiz-backend
      
      - name: Deploy
        run: |
          kubectl rollout restart deployment/lumenbiz-backend
```

---

## 🆘 Support

For deployment issues, check:
1. Application logs: `docker-compose logs -f`
2. Health endpoints: `/health`, `/health/ready`
3. Metrics: `/metrics`
