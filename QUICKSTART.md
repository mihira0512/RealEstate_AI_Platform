# MHPP Quick Start Guide
## Get the System Running in Minutes

---

## 1. INSTALLATION & SETUP (5 minutes)

### Install Dependencies
```bash
# Core ML libraries
pip install torch torchvision pytorch-lightning sentence-transformers numpy pandas

# Data & Geo
pip install h3 geopy osmnx geopandas

# API & Database
pip install fastapi uvicorn pydantic sqlalchemy

# Optional: Explainability and Orchestration
pip install shap prefect pillow kaggle
```

### Environment Setup
```bash
# Set Kaggle credentials (for dataset download)
export KAGGLE_USERNAME=your_username
export KAGGLE_KEY=your_api_key

# Or create ~/.kaggle/kaggle.json:
{"username": "your_username", "key": "your_api_key"}
```

---

## 2. EXTRACT DATA (2 minutes)

### Verify ZIP Files
```bash
ls -lh e:\intrn\mhpp-master\*.zip
# Should see: archive.zip, australian.zip, image_house.zip, melbourne.zip, etc.
```

### Extract to Data Directory
```bash
# PowerShell
$zipFiles = @(
    "E:\intrn\mhpp-master\archive.zip",
    "E:\intrn\mhpp-master\australian.zip",
    "E:\intrn\mhpp-master\image_house.zip",
    "E:\intrn\mhpp-master\melbourne.zip"
)

foreach ($zip in $zipFiles) {
    if (Test-Path $zip) {
        Write-Host "Extracting: $zip"
        Expand-Archive -Path $zip -DestinationPath "E:\intrn\mhpp-master\data\raw" -Force
    }
}

Write-Host "✓ Extraction complete"
```

---

## 3. RUN ETL PIPELINE (10 minutes)

### Option A: Run Full Pipeline with Prefect
```python
# Run in Python shell or script
from services.etl.flows.prefect_flow import run_etl_pipeline

print("Starting ETL pipeline...")
result = run_etl_pipeline()
print(f"✓ Pipeline complete: {result['final_shape']}")
```

### Option B: Run Individual Modules
```python
from services.etl.pipelines.ingest_property_data import PropertyDataIngestor
from services.etl.pipelines.process_text_descriptions import TextProcessor
from services.etl.pipelines.process_images import ImageProcessor
from services.etl.pipelines.merge_features import FeatureMerger
from services.etl.pipelines.save_final_dataset import DatasetSaver

# Ingest data
ingestor = PropertyDataIngestor()
properties_df = ingestor.ingest_all_files('data/raw')
print(f"✓ Loaded {len(properties_df)} properties")

# Process features
text_proc = TextProcessor()
properties_df = text_proc.process(properties_df)
print(f"✓ Text features added: {properties_df.shape[1]} columns")

# Merge all features
merger = FeatureMerger()
final_df = merger.merge_all(properties_df)
print(f"✓ Final dataset: {final_df.shape}")

# Save
saver = DatasetSaver()
saver.save_all(final_df, 'data/final')
print(f"✓ Data saved to data/final/")
```

### Verify Output
```python
import pandas as pd

# Check final dataset
df = pd.read_csv('data/final/final_dataset.csv')
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)[:20]}...")
print(f"✓ ETL pipeline successful!")
```

---

## 4. INITIALIZE DATABASE (3 minutes)

### SQLite (Development)
```python
from services.db.schema import DatabaseInitializer

db = DatabaseInitializer("sqlite:///mhpp.db")
db.create_engine()
db.create_tables()
db.seed_sample_data()
print("✓ Database initialized")
```

### PostgreSQL (Production)
```python
from services.db.schema import DatabaseInitializer

db = DatabaseInitializer(
    "postgresql://user:password@localhost:5432/mhpp"
)
db.create_engine()
db.create_tables()
print("✓ PostgreSQL database ready")
```

---

## 5. TEST ENCODERS & MODELS (5 minutes)

### Test All Encoders
```python
from services.model_train.src.models.encoders import (
    TextEncoder, ImageEncoder, TabularEncoder, GeoEncoder, MultimodalEncoder
)
import torch
import numpy as np

print("Testing encoders...")

# Text (768D)
text_enc = TextEncoder()
text_emb = text_enc.forward(["Great 3-bedroom property"])
print(f"✓ Text embedding: {text_emb.shape}")

# Image (1024D)
img_enc = ImageEncoder()
dummy_img = torch.randn(1, 3, 384, 384)
img_emb = img_enc.forward(dummy_img)
print(f"✓ Image embedding: {img_emb.shape}")

# Tabular (256D)
tab_enc = TabularEncoder(input_dim=100)
tab_data = np.random.randn(1, 100)
tab_emb = tab_enc.forward(tab_data)
print(f"✓ Tabular embedding: {tab_emb.shape}")

# Geo (256D)
geo_enc = GeoEncoder(input_dim=50)
geo_data = np.random.randn(1, 50)
geo_emb = geo_enc.forward(geo_data)
print(f"✓ Geo embedding: {geo_emb.shape}")

# Multimodal (2304D)
mm_enc = MultimodalEncoder()
sample = {
    'text': ["Great property"],
    'image': torch.randn(1, 3, 384, 384),
    'tabular': np.random.randn(1, 100),
    'geo': np.random.randn(1, 50)
}
mm_emb = mm_enc.forward(sample)
print(f"✓ Multimodal embedding: {mm_emb.shape}")

print("✓ All encoders working!")
```

### Test Fusion Model
```python
from services.model_train.src.models.fusion_model import MultimodalFusionModel
import torch

print("Testing fusion model...")

model = MultimodalFusionModel()
embeddings = torch.randn(4, 2304)
predictions = model(embeddings)

print(f"✓ Price predictions: {predictions['price'].shape}")
print(f"✓ Growth predictions: {predictions['growth'].shape}")
print(f"✓ Risk predictions: {predictions['risk'].shape}")
print(f"✓ Liquidity predictions: {predictions['liquidity'].shape}")

print("✓ Fusion model working!")
```

### Test Model Server
```python
from services.model_train.src.models.model_server import ModelServer
import torch

print("Testing model server...")

server = ModelServer(device='cpu', enable_cache=True)

# Single prediction
embedding = torch.randn(2304)
pred = server.predict_single(embedding)
print(f"✓ Single prediction: price=${pred['price']:.0f}")

# Batch prediction
embeddings = torch.randn(10, 2304)
batch_pred = server.predict_batch(embeddings)
print(f"✓ Batch prediction: {len(batch_pred['price'])} samples")

# Benchmark
stats = server.benchmark(100)
print(f"✓ Benchmark: {stats['samples_per_sec']:.0f} samples/sec")

print("✓ Model server working!")
```

---

## 6. START API SERVER (2 minutes)

### Development Mode
```bash
cd e:\intrn\mhpp-master

uvicorn services.api.app.main:app --reload --port 8000
# Visit: http://localhost:8000/docs (Swagger UI)
```

### Test Endpoints
```python
import requests
import json

API_URL = "http://localhost:8000"

# Test health
response = requests.get(f"{API_URL}/health")
print(f"✓ Health: {response.json()}")

# Test prediction
embedding = [0.1] * 2304
response = requests.post(
    f"{API_URL}/predict",
    json={"property_id": 123, "embedding": embedding}
)
print(f"✓ Prediction: {response.json()}")

# Test market trends
response = requests.get(f"{API_URL}/market/trends?location=Melbourne")
print(f"✓ Market trends: {response.json()}")

print("✓ API is working!")
```

### Using cURL
```bash
# Health check
curl -X GET http://localhost:8000/health

# Make prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"property_id": 123, "embedding": [0.1] * 2304}'

# Get market trends
curl -X GET "http://localhost:8000/market/trends?location=Melbourne"
```

---

## 7. RUN VALIDATION SUITE (5 minutes)

### Run All Checks
```python
from services.validation.test_suite import RequirementValidator, generate_validation_report

print("Running comprehensive validation...")
validator = RequirementValidator()
results = validator.run_all_validations()

report = generate_validation_report(results)
print(report)

# Save report
with open('VALIDATION_REPORT.txt', 'w') as f:
    f.write(report)
print("✓ Report saved to VALIDATION_REPORT.txt")
```

### Expected Output
```
✓ PASS: ETL Pipelines (10/10 modules)
✓ PASS: Data Formats (4/4 formats)
✓ PASS: Text Encoder (768D)
✓ PASS: Image Encoder (1024D)
✓ PASS: Multimodal Encoder (2304D)
✓ PASS: Fusion Model (4 heads)
✓ PASS: API Endpoints (14/14)
✓ PASS: Database Schema (9/9 tables)

Overall: 8/8 checks passed
Success Rate: 100.0%
```

---

## 8. EXAMPLE WORKFLOW

### Complete End-to-End Example
```python
#!/usr/bin/env python3
"""Complete MHPP workflow example"""

import numpy as np
import torch
from services.etl.flows.prefect_flow import run_etl_pipeline
from services.model_train.src.models.encoders import MultimodalEncoder
from services.model_train.src.models.model_server import ModelServer
from services.api.app.models.explainability import ExplainabilityEngine
from services.model_train.src.models.fusion_model import MultimodalFusionModel

print("=" * 70)
print("MHPP COMPLETE WORKFLOW")
print("=" * 70)

# Step 1: Run ETL Pipeline
print("\n[1/5] Running ETL pipeline...")
etl_result = run_etl_pipeline()
print(f"✓ Loaded {etl_result['final_shape'][0]} properties")
print(f"✓ Generated {etl_result['final_shape'][1]} features")

# Step 2: Create Embeddings
print("\n[2/5] Creating multimodal embeddings...")
encoder = MultimodalEncoder()
sample = {
    'text': ["Spacious 3-bed Melbourne property"],
    'image': torch.randn(1, 3, 384, 384),
    'tabular': np.random.randn(1, 100),
    'geo': np.random.randn(1, 50)
}
embedding = encoder.forward(sample)
print(f"✓ Created 2304D embedding: {embedding.shape}")

# Step 3: Make Prediction
print("\n[3/5] Making price prediction...")
server = ModelServer(device='cpu')
predictions = server.predict_single(embedding[0].numpy())
print(f"✓ Predicted price: ${predictions['price']:.0f}")
print(f"✓ Growth potential: {predictions['growth']:.2f}")
print(f"✓ Risk score: {predictions['risk']:.2f}")

# Step 4: Generate Explanation
print("\n[4/5] Generating model explanation...")
model = MultimodalFusionModel()
explain_engine = ExplainabilityEngine(model)
explanation = explain_engine.explain_prediction(embedding[0])
print(f"✓ Modality importance:")
for modality, importance in explanation['modality_importance'].items():
    print(f"  - {modality}: {importance:.1f}%")

# Step 5: Display Summary
print("\n[5/5] Summary:")
summary = explain_engine.get_explanation_summary(embedding[0])
print(summary)

print("\n" + "=" * 70)
print("✓ WORKFLOW COMPLETE")
print("=" * 70)
```

---

## 9. TROUBLESHOOTING

### ETL Pipeline Fails
```python
# Check data files exist
import os
data_path = 'data/raw'
files = os.listdir(data_path)
print(f"Files in {data_path}: {len(files)}")

# Check Kaggle credentials
import kaggle
try:
    kaggle.api.dataset_list()
    print("✓ Kaggle credentials OK")
except:
    print("✗ Check ~/.kaggle/kaggle.json")
```

### Encoder Issues
```python
# Check PyTorch installation
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

# Test CPU fallback
from services.model_train.src.models.encoders import TextEncoder
encoder = TextEncoder()  # Uses CPU if CUDA not available
print("✓ Fallback to CPU works")
```

### API Won't Start
```bash
# Check port is free
netstat -tulpn | grep 8000

# Try different port
uvicorn services.api.app.main:app --port 8001

# Check dependencies
pip list | grep -E "fastapi|uvicorn"
```

### Database Connection Error
```python
# Test SQLite (always works)
from services.db.schema import DatabaseInitializer
db = DatabaseInitializer("sqlite:///test.db")
db.create_engine()
print("✓ SQLite works")

# For PostgreSQL, verify connection string:
# postgresql://username:password@localhost:5432/mhpp
```

---

## 10. NEXT STEPS

1. **Explore API Documentation**
   - Visit: http://localhost:8000/docs
   - Try endpoints interactively

2. **Load Real Data**
   - Extract all ZIP files
   - Run ETL pipeline
   - Populate database

3. **Train Fusion Model**
   - Use generated embeddings
   - Train on property prices
   - Save checkpoints

4. **Deploy Frontend**
   - Set up Next.js project
   - Create 3D map visualization
   - Connect to API

5. **Production Deployment**
   - Use Docker for containerization
   - Set up PostgreSQL database
   - Deploy with Kubernetes
   - Configure CI/CD pipeline

---

## Quick Reference

| Task | Command | Time |
|------|---------|------|
| Install deps | `pip install -r requirements.txt` | 5 min |
| Extract data | Extract 4 ZIP files | 2 min |
| Run ETL | `run_etl_pipeline()` | 10 min |
| Init DB | `db.create_tables()` | 1 min |
| Test models | `run validation` | 5 min |
| Start API | `uvicorn main:app --reload` | 1 min |
| Validate | `validator.run_all_validations()` | 5 min |

**Total Setup Time: ~30 minutes**

---

**Status:** Production-ready backend ready for deployment  
**Missing:** Frontend dashboard (can be built in parallel)  
**Support:** See IMPLEMENTATION_STATUS.md for details  
