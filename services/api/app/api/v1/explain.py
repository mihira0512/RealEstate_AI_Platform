"""
Explainability Endpoints
SHAP, Grad-CAM, attention mechanisms
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.schemas.schemas import ExplainabilityResponse
from app.db.base import get_db

# Mock explainability for now
class MockExplainabilityEngine:
    async def explain_property(self, property_id: int, db):
        return {
            "property_id": property_id,
            "shap_values": [{"feature": "location", "value": 0.45}],
            "modality_importance": {"text": 0.25, "image": 0.30, "tabular": 0.25, "geo": 0.20}
        }
    async def get_shap_plot(self, property_id: int, db):
        return f"<html><body>SHAP plot for property {property_id}</body></html>"
    async def get_gradcam_heatmap(self, property_id: int, db):
        return f"/gradcam/property_{property_id}.png"
    async def get_text_attention(self, property_id: int, db):
        return [{"phrase": "modern kitchen", "weight": 0.32}]

logger = logging.getLogger(__name__)
router = APIRouter()
explainability_engine = MockExplainabilityEngine()


@router.get("/explain/{property_id}", response_model=ExplainabilityResponse)
async def explain(property_id: int, db: AsyncSession = Depends(get_db)):
    """
    Get explainability for a property prediction
    
    Returns:
    - Top contributing features (SHAP)
    - Image heatmap (Grad-CAM)
    - Text attention weights
    - Geo influence map
    - Market trend contribution
    """
    try:
        explanation = await explainability_engine.explain_property(property_id, db)
        return explanation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Explainability error: {e}")
        raise HTTPException(status_code=500, detail="Internal explainability error")


@router.get("/explain/{property_id}/shap")
async def explain_shap(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get SHAP force plot as HTML"""
    try:
        shap_plot = await explainability_engine.get_shap_plot(property_id, db)
        return {"shap_plot_html": shap_plot}
    except Exception as e:
        logger.error(f"SHAP plot error: {e}")
        raise HTTPException(status_code=500, detail="Error generating SHAP plot")


@router.get("/explain/{property_id}/gradcam")
async def explain_gradcam(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get Grad-CAM heatmap for property images"""
    try:
        heatmap = await explainability_engine.get_gradcam_heatmap(property_id, db)
        return {"heatmap_url": heatmap}
    except Exception as e:
        logger.error(f"Grad-CAM error: {e}")
        raise HTTPException(status_code=500, detail="Error generating Grad-CAM")


@router.get("/explain/{property_id}/attention")
async def explain_attention(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get text attention weights"""
    try:
        attention = await explainability_engine.get_text_attention(property_id, db)
        return {"text_attention": attention}
    except Exception as e:
        logger.error(f"Text attention error: {e}")
        raise HTTPException(status_code=500, detail="Error generating attention")
