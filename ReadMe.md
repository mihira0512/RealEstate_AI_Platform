# Real Estate AI Platform: multimodal house-price prediction services

An engineering prototype that turns a published multimodal house-price-prediction approach into a set of services:
- a FastAPI prediction API with explanations
- ETL pipelines
- a PyTorch fusion-model training service
- a Next.js map front end

> **Based on published research.** The approach, the Melbourne dataset and the code under `data/raw/` come from [4P0N/mhpp](https://github.com/4P0N/mhpp), the repository for *"A Multi-Modal Deep Learning Based Approach for House Price Prediction."* That repository has no open-source licence, so its code and data remain its authors' work. `data/raw/MultiLevelDenseLayerNN-main/` is also third-party research code. This repository's own work is in `services/`, `web/`, `scripts/` and `docs/`.

## What's in this repository

| Path | What it is |
|---|---|
| `services/api/` | **FastAPI** app ("MHPP – Multimodal Housing Price Predictor") with v1 routers for `auth`, `predict`, `explain` (SHAP KernelExplainer), `properties`, `geo`, `market` and `portfolio`; SQLAlchemy models and JWT security |
| `services/etl/` | **Prefect** flow and pipelines that ingest listings, compute geo, POI, temporal and demographic features, process images and text descriptions, and merge everything into one training dataset |
| `services/model-train/` | **PyTorch Lightning** multimodal fusion model: text encoder (transformers), image encoder (EfficientNetV2-S or ViT-B/16), tabular features, a multi-head fusion layer and a regression head; plus a model server with a prediction cache |
| `services/validation/` | Test suite for the services |
| `web/` | **Next.js** front end with a 3D map component |
| `docs/` | Architecture, API spec, data schema and deployment notes |
| `data/raw/` | Third-party research code and data (see note above) |

## Architecture

```
listings, images, text, POIs ──► Prefect ETL (services/etl) ──► merged feature set
                                                       │
                                                       ▼
                     PyTorch Lightning fusion model (services/model-train)
                     text + image + tabular/geo encoders ─► fusion ─► price
                                                       │
                                                       ▼
            FastAPI (services/api): /predict · /explain (SHAP) · /geo · /market · /portfolio
                                                       │
                                                       ▼
                                     Next.js map UI (web/)
```

## Tech stack

Python · FastAPI · SQLAlchemy · PostgreSQL (psycopg2) · Prefect · PyTorch / Lightning · torchvision · Hugging Face transformers · SHAP · XGBoost / LightGBM · Shapely · Next.js / TypeScript · Docker

## Status

- This is a prototype. No trained model weights or evaluation results are committed.
- See `docs/` for the intended architecture and API.
- Older generated status reports in the repository root describe planned rather than verified features.

## Credits

- Research, dataset and baseline code: [4P0N/mhpp](https://github.com/4P0N/mhpp). Please cite the original paper if you use the approach.
- The MIT licence in `LICENSE` covers only this repository's own code (`services/`, `web/`, `scripts/`, `docs/`), not `data/raw/`.

**Author of the services:** Mihira Puja · [LinkedIn](https://www.linkedin.com/in/mihira051214) · [GitHub](https://github.com/mihira0512)
