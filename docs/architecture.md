# Architecture Documentation

## System Overview

MHPP-Upgrade is a microservices-based real-estate AI platform with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (Next.js + React)               │
│          (Map View, 3D Visualization, Dashboard)            │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              FastAPI Backend (REST API)                     │
│  (/predict, /explain, /market, /geo, /portfolio)           │
└────────────┬────────────────────────┬──────────────┬────────┘
             │                        │              │
    ┌────────▼──────────┐  ┌─────────▼──────┐  ┌────▼─────────┐
    │   Model Server    │  │   PostgreSQL   │  │    Redis     │
    │  (GPU/CPU Serving)│  │   + PostGIS    │  │   (Cache)    │
    │                   │  │                │  │              │
    │ - Fusion Model    │  │ - Properties   │  │ - API Cache  │
    │ - Encoders        │  │ - Embeddings   │  │ - Job Queue  │
    │ - Explainability  │  │ - Predictions  │  │              │
    └─────────────────┬─┘  └────────────────┘  └──────────────┘
                      │
    ┌─────────────────▼──────────────────┐
    │   ETL Pipeline (Prefect)           │
    │                                    │
    │ - Data Ingestion                   │
    │ - Image Processing                 │
    │ - Geo Feature Computation          │
    │ - Text Embedding                   │
    │ - Feature Engineering              │
    └─────────────────┬──────────────────┘
                      │
    ┌─────────────────▼──────────────────┐
    │   Model Training (PyTorch Lightning)
    │                                    │
    │ - Multimodal Fusion Architecture   │
    │ - Hyperparameter Tuning (Optuna)   │
    │ - Experiment Tracking (MLflow)     │
    │ - Distributed Training             │
    └────────────────────────────────────┘
```

## Component Details

### 1. Frontend (Next.js)
**Location**: `web/app/`

Features:
- 3D map visualization (Deck.gl + Mapbox)
- Property details panel
- SHAP explainability charts
- Time slider for market evolution
- Portfolio simulator
- Natural language search

Technologies:
- Next.js 14 (React 18)
- Deck.gl for 3D visualization
- Three.js for building extrusion
- Plotly.js for charts
- Tailwind CSS for styling

### 2. FastAPI Backend
**Location**: `services/api/app/`

Modules:
```
api/
├── api/v1/
│   ├── predict.py      # /predict, /predict/raw, /predict/batch
│   ├── explain.py      # /explain/{id}, SHAP, Grad-CAM
│   ├── properties.py   # /property/{id}, /search
│   ├── market.py       # /market/trends, /market/forecast
│   ├── geo.py          # /geo/features, /geo/nearby, /geo/h3
│   └── portfolio.py    # /portfolio/simulate, /portfolio/optimize
├── models/
│   ├── model_server.py      # Central model serving
│   ├── fusion_model.py       # Multimodal fusion architecture
│   └── explainability.py     # SHAP, Grad-CAM, attention
├── db/
│   ├── base.py         # Database initialization
│   ├── models.py       # SQLAlchemy ORM models
│   └── crud.py         # Database operations
├── schemas/
│   └── schemas.py      # Pydantic request/response models
├── core/
│   ├── config.py       # Settings management
│   └── auth.py         # JWT authentication
└── utils/
    ├── geo_utils.py    # Geographic operations
    ├── portfolio_utils.py  # Portfolio analysis
    └── text_utils.py   # Text processing
```

### 3. Model Server
**Location**: `services/api/app/models/`

Responsibilities:
- Load multimodal encoders (images, text, tabular, geo)
- Perform inference on GPU/CPU
- Cache model weights
- Support batch predictions
- Generate explainability outputs

Supported modalities:
- **Images**: EfficientNetV2 / ViT (1024-dim embeddings)
- **Text**: Sentence-BERT / Instructor-XL (768-dim embeddings)
- **Tabular**: LightGBM / TabNet embeddings (128-dim)
- **Geo**: GraphSAGE / H3 grid (256-dim embeddings)

### 4. Database (PostgreSQL + PostGIS)
**Location**: Database schema

Core tables:
- `properties` - Property metadata
- `listing_text` - Descriptions + embeddings
- `property_images` - Images + embeddings
- `geo_features` - POI distances, walkability
- `poi_features` - POI counts by category
- `demographics` - Suburb-level census
- `temporal_market_trends` - Monthly price indices
- `model_predictions` - Prediction results with versioning

Indexes:
- B-tree on frequently filtered columns (suburb, postcode, property_type)
- GIST on spatial coordinates
- Hash on h3_index for hexagon queries

### 5. ETL Pipeline (Prefect)
**Location**: `services/etl/`

Flows:
```
main_etl_flow
├── ingest_listings      # Domain.com.au, RealEstate.com.au, CSVs
├── process_images       # Download, score, embed images
├── compute_geo_features # POI aggregation, walkability, crime
├── embed_text           # Sentence-BERT embeddings
└── store_features       # Save to PostgreSQL
```

### 6. Model Training (PyTorch Lightning)
**Location**: `services/model-train/src/`

Components:
```
models/
├── encoders.py         # Image, Text, Tabular, Geo encoders
├── fusion_model.py     # Multi-head attention fusion
└── lightning_module.py # PyTorch Lightning wrapper

data/
└── dataset.py          # MultimodalDataset loader

train.py
├── Hydra config management
├── PyTorch Lightning Trainer setup
├── MLflow experiment tracking
└── Optuna hyperparameter tuning
```

Training pipeline:
1. Load multimodal dataset
2. Create encoders for each modality
3. Fuse embeddings with multi-head attention
4. Train regression head for price prediction
5. Track experiments in MLflow
6. Hyperparameter tuning with Optuna
7. Save best model to model registry

## Data Flow

### Prediction Flow
```
Request (/predict)
  │
  ├─ Fetch Property (DB)
  │
  ├─ Load Embeddings
  │  ├─ Image embeddings (cached)
  │  ├─ Text embeddings (cached)
  │  ├─ Geo features (computed)
  │  └─ Tabular features
  │
  ├─ Fusion Model Inference
  │  ├─ Project to hidden space
  │  ├─ Multi-head attention
  │  └─ Regression head
  │
  ├─ Generate Prediction
  │  ├─ Price point
  │  ├─ Confidence interval
  │  ├─ Growth forecast
  │  ├─ Risk score
  │  └─ Liquidity score
  │
  ├─ Store in DB
  │
  └─ Cache Result (Redis)
```

### Explainability Flow
```
Request (/explain/{id})
  │
  ├─ Retrieve Prediction
  │
  ├─ Compute SHAP Values
  │  └─ Top contributing features
  │
  ├─ Generate Grad-CAM
  │  └─ Image region importance
  │
  ├─ Extract Text Attention
  │  └─ Important phrases/words
  │
  ├─ Compute Geo Influence
  │  └─ POI impact map
  │
  └─ Return Combined Explanation
```

## Deployment Architecture

### Local Development
```
docker-compose up --build
- All services in containers
- Hot reload for API & frontend
- Shared volumes for code
```

### Production (AWS/GCP)
```
┌──────────────────────────────────────┐
│         Load Balancer                │
│      (ALB / Cloud Load Balancer)     │
└──────────────┬───────────────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
┌───▼──────┐      ┌──────▼────┐
│  API Pod │      │  Web Pod   │
│ (Scaled) │      │ (Scaled)   │
└────┬─────┘      └────┬───────┘
     │                 │
     └────────┬────────┘
              │
    ┌─────────▼──────────┐
    │  Managed Database  │
    │  (RDS PostgreSQL)  │
    └────────────────────┘
    
    ┌────────────────────┐
    │  Redis Cluster     │
    │  (ElastiCache)     │
    └────────────────────┘
    
    ┌────────────────────┐
    │  Model Registry    │
    │  (S3 + MLflow)     │
    └────────────────────┘
```

## Scalability Considerations

### Horizontal Scaling
- Stateless API pods (Kubernetes)
- Load balancer distributes requests
- Shared PostgreSQL backend
- Redis cluster for caching

### Model Serving Optimization
- GPU instances for model inference
- Model quantization (INT8)
- Batch prediction for throughput
- Request caching with Redis

### Data Pipeline
- Prefect worker fleet
- Scheduled ETL jobs (e.g., daily data ingestion)
- Parallel image processing
- Async database writes

## Security

- JWT authentication on protected endpoints
- CORS middleware configuration
- SQL injection prevention (SQLAlchemy ORM)
- Input validation (Pydantic)
- Rate limiting per API key
- Environment-based secrets management
- HTTPS/TLS in production

## Monitoring & Observability

- **Logging**: Python logging + centralized logs (ELK)
- **Metrics**: Prometheus + Grafana
- **Tracing**: Jaeger / OpenTelemetry
- **Model Monitoring**: MLflow + custom dashboards
- **Alerts**: PagerDuty / Opsgenie

## Future Enhancements

1. **Advanced Models**:
   - Graph neural networks for neighborhood effects
   - Temporal modeling (LSTM/Transformer)
   - Ensemble methods combining multiple architectures

2. **Real-Time Features**:
   - Live market price updates
   - Streaming POI data
   - Dynamic demand indices

3. **Interpretability**:
   - LIME for local explanations
   - Feature interaction analysis
   - Counterfactual explanations

4. **Deployment**:
   - Multi-region deployment
   - Edge model deployment (TensorFlow Lite)
   - CI/CD pipeline improvements
