"""
Prediction Endpoints
/predict, /predict/raw, /predict/batch
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import logging

from app.schemas.schemas import (
    PredictionRequest, PredictionRawRequest, PredictionBatchRequest,
    PredictionResponse, PredictionBatchResponse
)
from app.db.base import get_db
from app.models.model_server import ModelServer

logger = logging.getLogger(__name__)
router = APIRouter()
model_server = ModelServer()


@router.post("/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest, db: AsyncSession = Depends(get_db)):
    """
    Predict price for a single property by ID
    
    - **property_id**: Property ID in database
    """
    try:
        result = await model_server.predict_by_id(request.property_id, db)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal prediction error")


@router.post("/predict/raw", response_model=PredictionResponse)
async def predict_raw(request: PredictionRawRequest):
    """
    Predict from raw property inputs (no database lookup)
    
    Returns prediction without stored record
    """
    try:
        result = await model_server.predict_raw(request.dict())
        return result
    except Exception as e:
        logger.error(f"Raw prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal prediction error")


@router.post("/predict/batch", response_model=PredictionBatchResponse)
async def predict_batch(request: PredictionBatchRequest, db: AsyncSession = Depends(get_db)):
    """
    Batch predict for multiple properties
    
    - **property_ids**: List of property IDs (up to 1000)
    """
    if len(request.property_ids) > 1000:
        raise HTTPException(
            status_code=400,
            detail="Maximum 1000 properties per batch request"
        )

    try:
        results = await model_server.predict_batch(request.property_ids, db)
        return PredictionBatchResponse(
            predictions=results["predictions"],
            total=len(request.property_ids),
            successful=results["successful"],
            failed=results["failed"],
        )
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail="Internal batch prediction error")
