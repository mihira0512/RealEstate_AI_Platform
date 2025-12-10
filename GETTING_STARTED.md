# Getting Started with MHPP-Upgrade

## Quick Start (5 Minutes)

### 1. Start Services with Docker Compose
```bash
docker-compose up --build
```

This starts:
- PostgreSQL database on :5432
- Redis cache on :6379
- FastAPI backend on :8000
- Next.js frontend on :3000
- MLflow tracking on :5000

### 2. Access the Platform
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **MLflow**: http://localhost:5000

### 3. Seed Sample Data
```bash
# In another terminal
python scripts/seed_db.py
```

### 4. Test the API
```bash
# Single prediction
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{"property_id": 1}'

# Raw prediction
curl -X POST http://localhost:8000/api/v1/predict/raw \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": -37.8136,
    "longitude": 144.9631,
    "bedrooms": 3,
    "bathrooms": 2,
    "land_size_m2": 450
  }'

# Get property details
curl http://localhost:8000/api/v1/property/1

# Get explanations
curl http://localhost:8000/api/v1/explain/1

# Market trends
curl http://localhost:8000/api/v1/market/trends/Melbourne
```

## Project Structure Overview

```
mhpp-upgrade/
├── services/
│   ├── api/              # FastAPI backend
│   ├── etl/              # ETL pipeline
│   └── model-train/      # Model training
├── web/                  # Next.js frontend
├── docs/                 # Documentation
├── scripts/              # Utility scripts
├── docker-compose.yml    # Service orchestration
└── README.md             # Project README
```

## Development Workflow

### Local Development (Without Docker)

#### 1. Setup Python Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r services/api/requirements.txt
```

#### 2. Setup Database
```bash
# Install PostgreSQL with PostGIS
# macOS: brew install postgresql postgis
# Ubuntu: apt-get install postgresql postgresql-contrib postgis
# Windows: Download from postgresql.org

# Start PostgreSQL
# macOS: brew services start postgresql
# Ubuntu: sudo systemctl start postgresql

# Create database
createdb mhpp
```

#### 3. Setup Redis
```bash
# macOS: brew install redis
# Ubuntu: apt-get install redis-server
# Windows: Download from redis.io

# Start Redis
redis-server
```

#### 4. Set Environment Variables
```bash
cp .env.example .env
# Edit .env with your configuration
```

#### 5. Start API
```bash
cd services/api
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 6. Start Frontend (New Terminal)
```bash
cd web/app
npm install
npm run dev
```

#### 7. Seed Data
```bash
python scripts/seed_db.py
```

### Frontend Development

```bash
cd web/app

# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Type check
npm run type-check

# Lint
npm run lint
```

### Model Training

```bash
cd services/model-train

# Install dependencies
pip install -r requirements.txt

# Start training
python src/train.py

# With custom config
python src/train.py training.epochs=50 training.batch_size=64
```

### ETL Pipeline

```bash
cd services/etl

# Install dependencies
pip install -r requirements.txt

# Run ETL flow
python -m prefect.cli flow run flows/prefect_flow.py:main_etl_flow
```

## Key Concepts

### Multimodal Fusion
The system combines multiple data modalities:
- **Images**: Property photos encoded with ViT/EfficientNet
- **Text**: Listing descriptions encoded with Sentence-BERT
- **Tabular**: Property features (bedrooms, bathrooms, size)
- **Geographic**: POI distances, walkability, crime scores
- **Temporal**: Historical price trends

These are fused using multi-head cross-attention to predict price.

### Explainability
The `/explain/{property_id}` endpoint returns:
- SHAP values showing feature importance
- Grad-CAM heatmaps for image regions
- Text attention weights for important phrases
- Geospatial influence maps
- Market trend contributions

### Model Versioning
All models are tracked in MLflow:
- Experiment tracking (metrics, parameters)
- Model registry (version management)
- Artifact storage (weights, encoders)

## API Endpoints Quick Reference

### Predictions
```
POST   /api/v1/predict            # Single prediction
POST   /api/v1/predict/raw        # Raw input prediction
POST   /api/v1/predict/batch      # Batch predictions (up to 1000)
```

### Properties
```
GET    /api/v1/property/{id}      # Get property
GET    /api/v1/property/search    # Search properties
GET    /api/v1/property/{id}/details  # Full details
```

### Explainability
```
GET    /api/v1/explain/{id}       # Full explanation
GET    /api/v1/explain/{id}/shap  # SHAP plot
GET    /api/v1/explain/{id}/gradcam  # Image heatmap
GET    /api/v1/explain/{id}/attention # Text attention
```

### Market Intelligence
```
GET    /api/v1/market/trends/{suburb}      # Historical trends
GET    /api/v1/market/forecast/{suburb}    # Future forecast
GET    /api/v1/market/top-suburbs          # Top performers
```

### Geographic
```
GET    /api/v1/geo/features/{id}   # Geo features
POST   /api/v1/geo/nearby          # Nearby POIs
GET    /api/v1/geo/h3/{index}      # Properties in H3
GET    /api/v1/geo/heatmap/{suburb} # Price heatmap
```

### Portfolio
```
POST   /api/v1/portfolio/simulate  # Simulate returns
GET    /api/v1/portfolio/risk-metrics  # Risk analysis
GET    /api/v1/portfolio/optimization  # Recommendations
```

## Database Schema

**Core Tables**:
- `properties` - Property metadata
- `listing_text` - Descriptions + embeddings
- `property_images` - Images + embeddings
- `geo_features` - Geographic features
- `poi_features` - POI counts
- `demographics` - Suburb data
- `temporal_market_trends` - Price history
- `model_predictions` - Predictions with versions

See `docs/data_schema.md` for full schema.

## Testing

### Run Tests
```bash
# All tests
pytest services/api/tests

# Specific test file
pytest services/api/tests/test_predict.py

# With coverage
pytest --cov=services/api/app services/api/tests
```

### Lint & Format
```bash
# Lint
flake8 services/api/app

# Format
black services/
isort services/

# Type check
mypy services/api/app --ignore-missing-imports
```

## Deployment

### Docker
```bash
# Build
docker-compose build

# Run
docker-compose up -d

# Logs
docker-compose logs -f api

# Stop
docker-compose down
```

### Cloud Deployment
See `docs/deployment.md` for:
- AWS (ECS + RDS)
- GCP (Cloud Run + Cloud SQL)
- Kubernetes

## Troubleshooting

### API won't start
```bash
# Check logs
docker logs mhpp_api

# Check database connection
docker exec mhpp_api python -c "from app.db.base import engine; print(engine)"
```

### Database connection error
```bash
# Check PostgreSQL is running
psql -U postgres -d mhpp -c "SELECT 1"

# Check environment variables
echo $DATABASE_URL
```

### Frontend not loading
```bash
# Check Next.js build
docker logs mhpp_web

# Rebuild
docker-compose build web
```

### Model inference slow
```bash
# Check model loaded
curl http://localhost:8000/api/v1/predict/raw -X POST \
  -H "Content-Type: application/json" \
  -d '{"latitude": -37.8, "longitude": 144.9}'

# Enable GPU if available
ENABLE_GPU=true docker-compose up api
```

## Next Steps

1. **Explore Data**: Check `scripts/seed_db.py` for sample data structure
2. **Read Docs**: See `docs/` folder for detailed documentation
3. **Try API**: Use Swagger UI at http://localhost:8000/docs
4. **Customize Model**: Edit `services/model-train/src/models/fusion_model.py`
5. **Deploy**: Follow `docs/deployment.md` for production setup

## Performance Tips

- Use batch predictions for multiple properties
- Cache frequently accessed properties with Redis
- Enable GPU for faster inference
- Use connection pooling for database
- Monitor with MLflow and Prometheus

## Security

- Update `SECRET_KEY` in production
- Use environment variables for secrets
- Enable JWT authentication
- Configure CORS properly
- Use HTTPS in production
- Rotate database passwords

## Resources

- **API Docs**: http://localhost:8000/docs
- **OpenAPI Spec**: http://localhost:8000/api/openapi.json
- **Architecture**: docs/architecture.md
- **API Reference**: docs/api_spec.md
- **Data Schema**: docs/data_schema.md
- **Deployment**: docs/deployment.md

## Support

- Issues: GitHub Issues
- Discussions: GitHub Discussions
- Email: support@mhpp-upgrade.local

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests & lint
5. Submit a pull request

## License

MIT License - See LICENSE file

---

**Let's get started!** 🚀

```bash
docker-compose up --build
```

Then visit http://localhost:3000
