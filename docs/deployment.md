# Deployment Guide

## Prerequisites

- Docker & Docker Compose installed
- Python 3.11+ (for local development)
- Node.js 20+ (for frontend development)
- PostgreSQL client tools
- AWS/GCP CLI (for cloud deployment)

## Local Development

### 1. Clone Repository
```bash
git clone <repository-url>
cd mhpp-upgrade
```

### 2. Environment Setup
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/mhpp
# REDIS_URL=redis://localhost:6379/0
# DEBUG=true
```

### 3. Start Services
```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up -d
```

### 4. Initialize Database
```bash
# Connect to database
docker exec -it mhpp_api python -c "from app.db.base import init_db; import asyncio; asyncio.run(init_db())"

# Load sample data
python scripts/seed_db.py
```

### 5. Access Services
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000
- MLflow: http://localhost:5000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Production Deployment

### AWS Deployment (ECS + RDS)

#### 1. Create Infrastructure
```bash
cd infra/terraform
terraform init
terraform plan
terraform apply
```

#### 2. Build & Push Docker Images
```bash
# Build images
docker-compose build

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag mhpp-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/mhpp-api:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/mhpp-api:latest

docker tag mhpp-web:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/mhpp-web:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/mhpp-web:latest
```

#### 3. Deploy to ECS
```bash
# Update ECS task definitions
aws ecs update-service \
  --cluster mhpp-cluster \
  --service mhpp-api \
  --force-new-deployment

# Monitor deployment
aws ecs describe-services \
  --cluster mhpp-cluster \
  --services mhpp-api
```

### GCP Deployment (Cloud Run + Cloud SQL)

#### 1. Create Project
```bash
gcloud projects create mhpp-project
gcloud config set project mhpp-project
```

#### 2. Create Cloud SQL Instance
```bash
gcloud sql instances create mhpp-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1
```

#### 3. Deploy to Cloud Run
```bash
# API
gcloud run deploy mhpp-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --set-env-vars DATABASE_URL=postgresql://...

# Frontend
gcloud run deploy mhpp-web \
  --source ./web \
  --platform managed \
  --region us-central1
```

## Kubernetes Deployment

### 1. Create Kubernetes Cluster
```bash
# GKE
gcloud container clusters create mhpp-cluster \
  --zone us-central1-a \
  --num-nodes 3 \
  --machine-type n1-standard-2

# EKS
eksctl create cluster --name mhpp-cluster --region us-east-1
```

### 2. Deploy Services
```bash
# Apply manifests
kubectl apply -f infra/k8s/

# Check deployment
kubectl get pods
kubectl get services

# Port forward for local testing
kubectl port-forward svc/mhpp-api 8000:8000
```

### 3. Configure Auto-scaling
```bash
# HPA for API
kubectl autoscale deployment mhpp-api \
  --min=2 \
  --max=10 \
  --cpu-percent=70

# HPA for Frontend
kubectl autoscale deployment mhpp-web \
  --min=2 \
  --max=5 \
  --cpu-percent=80
```

## Model Deployment

### 1. Export Model
```bash
# From MLflow
mlflow models download-uri -u mlruns/<experiment-id>/<run-id>/artifacts/model
```

### 2. Package for Serving
```bash
# Option 1: TensorFlow Serving (if using TensorFlow)
docker run -p 8501:8501 \
  -v /path/to/model:/models/mhpp \
  -e MODEL_NAME=mhpp \
  tensorflow/serving

# Option 2: Custom FastAPI container
docker build -f Dockerfile.model-serving -t mhpp-model:latest .
docker run -p 8001:8001 mhpp-model:latest
```

### 3. Load Balance
```bash
# Distribute inference across multiple GPU instances
# Use model registry for version management
# Implement canary deployments
```

## Monitoring

### 1. Set Up Logging
```bash
# CloudWatch (AWS)
aws logs create-log-group --log-group-name /ecs/mhpp

# Cloud Logging (GCP)
gcloud logging sinks create mhpp-sink \
  bigquery.googleapis.com/projects/mhpp/datasets/logs
```

### 2. Configure Metrics
```bash
# Prometheus scrape config
# - /api/metrics
# - /model/metrics

# Grafana dashboards
# - API response time
# - Model inference latency
# - Database query performance
# - Cache hit rate
```

### 3. Set Up Alerts
```bash
# Alert rules
- High API latency (>1s)
- High error rate (>5%)
- Model prediction failures
- Database connection issues
- Out of memory
```

## CI/CD Pipeline

### 1. GitHub Actions
```yaml
# .github/workflows/deploy.yml
- Lint & test on push
- Build Docker images
- Push to registry
- Deploy to staging
- Run integration tests
- Deploy to production (on tag)
```

### 2. Deploy to Staging
```bash
# Automatic on merge to develop
- Run full test suite
- Deploy to staging environment
- Run smoke tests
- Send notification
```

### 3. Production Release
```bash
# On git tag (v1.0.0)
- Build and test
- Push images to registry
- Deploy to production
- Run health checks
- Notify team
```

## Backup & Recovery

### Database Backups
```bash
# Daily automated backups
aws rds create-db-snapshot \
  --db-instance-identifier mhpp-db \
  --db-snapshot-identifier mhpp-db-backup-$(date +%Y%m%d)

# Restore
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier mhpp-db-restored \
  --db-snapshot-identifier mhpp-db-backup-20240101
```

### Model Backups
```bash
# Archive trained models
gsutil -m cp -r gs://mhpp-models/production/* gs://mhpp-backups/models/$(date +%Y%m%d)/
```

## Troubleshooting

### API Not Starting
```bash
# Check logs
docker logs mhpp_api

# Check database connection
docker exec mhpp_api python -c "from app.db.base import engine; print(engine)"

# Migrate database
docker exec mhpp_api alembic upgrade head
```

### Model Serving Issues
```bash
# Check model file
ls -lah /models/latest/

# Test inference manually
curl -X POST http://localhost:8000/api/v1/predict/raw \
  -H "Content-Type: application/json" \
  -d '{"latitude": -37.8, "longitude": 144.9, ...}'
```

### Frontend Not Loading
```bash
# Check Next.js build
docker logs mhpp_web

# Rebuild frontend
docker-compose build web
docker-compose up web
```

## Performance Tuning

### Database
```sql
-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM properties WHERE suburb = 'Melbourne';

-- Create indexes for slow queries
CREATE INDEX idx_suburb_postcode ON properties(suburb, postcode);

-- Vacuum and analyze
VACUUM ANALYZE properties;
```

### API
```python
# Enable response caching
# Use connection pooling
# Batch requests
# Enable compression

# Benchmark
ab -n 1000 -c 100 http://localhost:8000/health
```

### Model
```python
# Use quantization (INT8/FP16)
# Batch inference requests
# Implement request caching
# Use GPU acceleration
```

## Maintenance

### Regular Tasks
- Monitor disk space
- Update dependencies monthly
- Backup databases daily
- Rotate logs weekly
- Review metrics and alerts

### Health Checks
```bash
# API health
curl http://localhost:8000/health

# Database connectivity
python -c "import psycopg2; psycopg2.connect('...')"

# Model serving
curl http://localhost:8001/v1/models/mhpp
```
