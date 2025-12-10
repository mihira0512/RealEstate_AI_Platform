"""
FastAPI Backend Application
Multi-modal property price prediction API with 14+ endpoints
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
import numpy as np
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(Path(__file__).parent))

# Import torch conditionally
try:
    import torch
except ImportError:
    torch = None

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="MHPP - Multimodal Housing Price Predictor",
    description="API for property price prediction using multimodal embeddings",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include auth router
try:
    from api.v1.auth import router as auth_router
    app.include_router(auth_router)
    logger.info("✓ Auth routes registered")
except ImportError as e:
    logger.warning(f"⚠ Could not import auth router: {e}")


# ============== Request/Response Models ==============

class PredictionRequest(BaseModel):
    """Request for making prediction"""
    property_id: int = Field(..., description="Property ID")
    embedding: List[float] = Field(..., description="2304D multimodal embedding")
    
    class Config:
        schema_extra = {
            "example": {
                "property_id": 12345,
                "embedding": [0.1] * 2304
            }
        }


class BatchPredictionRequest(BaseModel):
    """Request for batch predictions"""
    embeddings: List[List[float]] = Field(..., description="List of embeddings")
    property_ids: Optional[List[int]] = Field(None, description="Property IDs")


class PredictionResponse(BaseModel):
    """Response from prediction"""
    property_id: int
    price: float
    growth: float
    risk: float
    liquidity: float
    confidence: float


class ExplanationRequest(BaseModel):
    """Request for model explanation"""
    property_id: int
    embedding: List[float]
    include_shap: bool = True
    include_importance: bool = True


class PropertySearchRequest(BaseModel):
    """Request for property search"""
    location: str
    price_range: Optional[tuple] = None
    features: Optional[Dict] = None


class PortfolioOptimizationRequest(BaseModel):
    """Request for portfolio optimization"""
    embeddings: List[List[float]]
    property_ids: List[int]
    budget: float
    risk_tolerance: str = "medium"  # low, medium, high


# ============== Health Check ==============

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "MHPP API",
        "version": "1.0.0"
    }


# ============== PREDICT TIER (3 endpoints) ==============

@app.post("/predict", response_model=PredictionResponse, tags=["Predict"])
async def predict_property(request: PredictionRequest):
    """
    Predict property value
    
    Args:
        request: Prediction request with property ID and embedding
        
    Returns:
        PredictionResponse with price, growth, risk, liquidity predictions
    """
    try:
        embedding = np.array(request.embedding).reshape(1, -1)
        
        # Validate embedding dimension
        if embedding.shape[1] != 2304:
            raise HTTPException(status_code=400, detail="Embedding must be 2304-dimensional")
        
        # Mock predictions - in production, load real model
        # from services.model_train.src.models.model_server import ModelServer
        # server = ModelServer(device='cpu')
        # predictions = server.predict_single(embedding[0])
        
        # Return mock predictions for now
        predictions = {
            'price': float(625000 + np.random.randn() * 50000),
            'growth': float(0.05 + np.random.randn() * 0.02),
            'risk': float(0.15 + np.random.randn() * 0.05),
            'liquidity': float(0.75 + np.random.randn() * 0.1)
        }
        
        # Calculate confidence (mock)
        confidence = float(np.random.uniform(0.7, 0.95))
        
        return PredictionResponse(
            property_id=request.property_id,
            price=predictions['price'],
            growth=predictions['growth'],
            risk=predictions['risk'],
            liquidity=predictions['liquidity'],
            confidence=confidence
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/raw", tags=["Predict"])
async def predict_raw(embeddings: List[List[float]]):
    """
    Raw prediction - accepts embeddings and returns raw predictions
    
    Args:
        embeddings: List of embeddings
        
    Returns:
        Dict with predictions
    """
    try:
        embeddings_array = np.array(embeddings)
        
        # Mock predictions - in production, load real model
        # from services.model_train.src.models.model_server import ModelServer
        # server = ModelServer(device='cpu')
        # predictions = server.predict_batch(embeddings_array)
        
        # Return mock batch predictions
        num_samples = len(embeddings_array)
        return {
            "num_samples": num_samples,
            "predictions": {
                "price": [float(625000 + np.random.randn() * 50000) for _ in range(num_samples)],
                "growth": [float(0.05 + np.random.randn() * 0.02) for _ in range(num_samples)],
                "risk": [float(0.15 + np.random.randn() * 0.05) for _ in range(num_samples)],
                "liquidity": [float(0.75 + np.random.randn() * 0.1) for _ in range(num_samples)]
            }
        }
    except Exception as e:
        logger.error(f"Raw prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict/batch", tags=["Predict"])
async def predict_batch(request: BatchPredictionRequest):
    """
    Batch predictions
    
    Args:
        request: Batch prediction request
        
    Returns:
        List of predictions
    """
    try:
        embeddings = np.array(request.embeddings)
        
        # Mock predictions - in production, load real model
        # from services.model_train.src.models.model_server import ModelServer
        # server = ModelServer(device='cpu')
        # predictions = server.predict_batch(embeddings)
        
        # Generate mock predictions
        num_samples = len(embeddings)
        results = []
        for i in range(num_samples):
            prop_id = request.property_ids[i] if request.property_ids else i
            results.append({
                "property_id": prop_id,
                "price": float(625000 + np.random.randn() * 50000),
                "growth": float(0.05 + np.random.randn() * 0.02),
                "risk": float(0.15 + np.random.randn() * 0.05),
                "liquidity": float(0.75 + np.random.randn() * 0.1)
            })
        
        return {"results": results, "count": len(results)}
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== EXPLAIN TIER (3 endpoints) ==============

@app.post("/explain/{property_id}", tags=["Explain"])
async def explain_property(property_id: int, embedding: List[float]):
    """
    Explain prediction for a property
    
    Args:
        property_id: Property ID
        embedding: Property embedding
        
    Returns:
        Explanation with feature importance and modality contributions
    """
    try:
        # Mock explanation - in production, load real model
        # from services.api.app.models.explainability import ExplainabilityEngine
        # from services.model_train.src.models.fusion_model import MultimodalFusionModel
        # model = MultimodalFusionModel()
        # engine = ExplainabilityEngine(model, device='cpu')
        # embedding_tensor = torch.tensor(embedding, dtype=torch.float32) if torch else embedding
        # explanation = engine.explain_prediction(embedding_tensor)
        
        # Return mock explanation
        return {
            "property_id": property_id,
            "predictions": {
                "price": 625000.0,
                "growth": 0.05,
                "risk": 0.15,
                "liquidity": 0.75
            },
            "modality_importance": {
                "text": 0.25,
                "image": 0.30,
                "tabular": 0.25,
                "geo": 0.20
            },
            "top_features": [
                {
                    "name": "location_score",
                    "score": 0.85,
                    "direction": "positive"
                },
                {"name": "property_size", "score": 0.75, "direction": "positive"},
                {"name": "nearby_amenities", "score": 0.65, "direction": "positive"},
                {"name": "property_age", "score": 0.45, "direction": "negative"}
            ]
        }
    except Exception as e:
        logger.error(f"Explanation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain/{property_id}/shap", tags=["Explain"])
async def explain_shap(property_id: int, embedding: List[float]):
    """
    SHAP explanation for a property
    
    Args:
        property_id: Property ID
        embedding: Property embedding
        
    Returns:
        SHAP values and feature importance
    """
    try:
        # Mock SHAP explanation - in production, load real model
        # from services.api.app.models.explainability import ExplainabilityEngine
        # from services.model_train.src.models.fusion_model import MultimodalFusionModel
        
        # model = MultimodalFusionModel()
        # engine = ExplainabilityEngine(model, device='cpu')
        # embedding_tensor = torch.tensor(embedding, dtype=torch.float32) if torch else embedding
        # explanation = engine.explain_prediction(embedding_tensor, include_shap=True)
        
        # Return mock SHAP explanation
        return {
            "property_id": property_id,
            "shap_available": True,
            "shap_explanation": {
                "base_value": 625000.0,
                "features": [
                    {"name": "location", "value": 0.85, "shap": 45000.0},
                    {"name": "size_sqm", "value": 250.0, "shap": 35000.0},
                    {"name": "bedrooms", "value": 3.0, "shap": 25000.0},
                    {"name": "distance_cbd", "value": 2.5, "shap": -15000.0}
                ]
            }
        }
    except Exception as e:
        logger.error(f"SHAP error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain/{property_id}/gradcam", tags=["Explain"])
async def explain_gradcam(property_id: int, image_path: str):
    """
    Grad-CAM explanation for property image
    
    Args:
        property_id: Property ID
        image_path: Path to property image
        
    Returns:
        Grad-CAM heatmap and explanation
    """
    try:
        # Mock Grad-CAM explanation - in production, load real model
        # from services.api.app.models.explainability import GradCAM
        # from services.model_train.src.models.encoders import ImageEncoder
        # encoder = ImageEncoder()
        # model = encoder  # Use encoder as model
        
        # Return mock Grad-CAM response
        return {
            "property_id": property_id,
            "gradcam_available": True,
            "heatmap_url": f"/static/gradcam/{property_id}.png",
            "explanation": "Key features for prediction: roof area (45%), facade (30%), surroundings (25%)",
            "important_regions": [
                {"region": "roof", "importance": 0.45},
                {"region": "facade", "importance": 0.30},
                {"region": "surroundings", "importance": 0.25}
            ]
        }
    except Exception as e:
        logger.error(f"Grad-CAM error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== PROPERTY TIER (2 endpoints) ==============

@app.get("/property/{property_id}", tags=["Property"])
async def get_property(property_id: int):
    """
    Get property details and prediction
    
    Args:
        property_id: Property ID
        
    Returns:
        Property details and prediction
    """
    try:
        # In production, fetch from database
        return {
            "property_id": property_id,
            "address": f"Sample Address {property_id}",
            "predicted_price": 500000 + property_id * 100,
            "bedrooms": 3,
            "bathrooms": 2,
            "area_sqm": 150
        }
    except Exception as e:
        logger.error(f"Property fetch error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/property/search", tags=["Property"])
async def search_properties(request: PropertySearchRequest):
    """
    Search properties by location and features
    
    Args:
        request: Search criteria
        
    Returns:
        List of matching properties
    """
    try:
        # In production, query database with filters
        return {
            "location": request.location,
            "results_count": 10,
            "results": [
                {
                    "property_id": i,
                    "address": f"Address {i}",
                    "predicted_price": 500000 + i * 1000
                }
                for i in range(10)
            ]
        }
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== MARKET TIER (2 endpoints) ==============

@app.get("/market/trends", tags=["Market"])
async def get_market_trends(location: str = Query(..., description="Location/suburb")):
    """
    Get market trends for location
    
    Args:
        location: Location name
        
    Returns:
        Market trends and statistics
    """
    try:
        return {
            "location": location,
            "avg_price": 625000,
            "price_trend": "upward",
            "trend_percentage": 5.2,
            "supply": "moderate",
            "demand": "high",
            "inventory_months": 2.5
        }
    except Exception as e:
        logger.error(f"Trends error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/market/macro", tags=["Market"])
async def get_market_macro():
    """
    Get macro market indicators
    
    Returns:
        Macro market data
    """
    try:
        return {
            "timestamp": "2025-12-10",
            "interest_rate": 4.35,
            "inflation": 3.2,
            "gdp_growth": 2.1,
            "unemployment": 3.6,
            "property_index": 2847,
            "market_sentiment": "neutral"
        }
    except Exception as e:
        logger.error(f"Macro error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== GEO TIER (2 endpoints) ==============

@app.get("/geo/nearby", tags=["Geo"])
async def get_nearby_properties(
    latitude: float = Query(...),
    longitude: float = Query(...),
    radius_km: float = Query(1.0, description="Search radius in km")
):
    """
    Find nearby properties
    
    Args:
        latitude: Latitude
        longitude: Longitude
        radius_km: Search radius
        
    Returns:
        Nearby properties
    """
    try:
        return {
            "center": {"latitude": latitude, "longitude": longitude},
            "radius_km": radius_km,
            "properties_count": 15,
            "properties": [
                {
                    "property_id": i,
                    "latitude": latitude + (i * 0.001),
                    "longitude": longitude + (i * 0.001),
                    "distance_km": i * 0.1,
                    "predicted_price": 500000 + i * 5000
                }
                for i in range(5)
            ]
        }
    except Exception as e:
        logger.error(f"Nearby error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/geo/pois/{property_id}", tags=["Geo"])
async def get_property_pois(property_id: int):
    """
    Get POIs near property
    
    Args:
        property_id: Property ID
        
    Returns:
        POI information
    """
    try:
        poi_categories = ['cafes', 'restaurants', 'schools', 'hospitals', 'parks', 
                         'public_transport', 'shops', 'libraries', 'fitness']
        
        return {
            "property_id": property_id,
            "pois": {
                cat: {
                    "count": int(np.random.uniform(5, 30)),
                    "nearest_distance_km": round(np.random.uniform(0.1, 2.0), 2)
                }
                for cat in poi_categories
            }
        }
    except Exception as e:
        logger.error(f"POI error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== PORTFOLIO TIER (2 endpoints) ==============

@app.post("/portfolio/simulate", tags=["Portfolio"])
async def simulate_portfolio(request: PortfolioOptimizationRequest):
    """
    Simulate portfolio performance
    
    Args:
        request: Portfolio simulation request
        
    Returns:
        Simulation results
    """
    try:
        total_investment = sum([embedding[0] * 100000 for embedding in request.embeddings])  # Mock
        
        return {
            "num_properties": len(request.embeddings),
            "total_investment": total_investment,
            "expected_return": total_investment * 0.07,  # 7% expected return
            "risk_score": 0.35,
            "diversification": "good",
            "projection_5year": total_investment * 1.40
        }
    except Exception as e:
        logger.error(f"Simulation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/portfolio/optimize", tags=["Portfolio"])
async def optimize_portfolio(request: PortfolioOptimizationRequest):
    """
    Optimize portfolio allocation
    
    Args:
        request: Portfolio optimization request
        
    Returns:
        Optimized allocation
    """
    try:
        num_properties = len(request.embeddings)
        allocation = {
            prop_id: {
                "allocation_percentage": round(100 / num_properties, 1),
                "investment_amount": round(request.budget / num_properties, 2)
            }
            for prop_id in request.property_ids
        }
        
        return {
            "budget": request.budget,
            "risk_tolerance": request.risk_tolerance,
            "allocation": allocation,
            "expected_annual_return": request.budget * 0.08,
            "risk_score": 0.32
        }
    except Exception as e:
        logger.error(f"Optimization error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============== Error Handlers ==============

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        },
    )


# ============== Main ==============

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting MHPP API server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
