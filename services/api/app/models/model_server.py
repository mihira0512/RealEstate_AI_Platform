"""
Model Server - Central inference engine
Loads models, handles predictions, GPU management
"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.fusion_model import FusionModel
from app.core.config import get_settings
from app.db.models import Property, ModelPrediction

logger = logging.getLogger(__name__)
settings = get_settings()


class ModelServer:
    """Central model serving engine"""

    def __init__(self):
        """Initialize model server"""
        self.model: Optional[FusionModel] = None
        self.model_version = settings.MODEL_VERSION
        self.enable_gpu = settings.ENABLE_GPU
        self._load_model()

    def _load_model(self):
        """Load multimodal fusion model"""
        try:
            logger.info(f"Loading model version: {self.model_version}")
            self.model = FusionModel(
                model_path=settings.MODEL_CACHE_DIR,
                version=self.model_version,
                enable_gpu=self.enable_gpu
            )
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            # Fallback: create mock model for development
            self.model = FusionModel(enable_gpu=False)

    async def predict_by_id(self, property_id: int, db: AsyncSession) -> Dict[str, Any]:
        """
        Predict price for property by ID
        
        Retrieves property from DB, assembles multimodal input, makes prediction
        """
        # Fetch property from DB
        result = await db.execute(
            select(Property).where(Property.property_id == property_id)
        )
        prop = result.scalars().first()

        if not prop:
            raise ValueError(f"Property {property_id} not found")

        # Assemble multimodal input
        multimodal_input = self._prepare_multimodal_input(prop)

        # Run inference
        if self.model is None:
            raise ValueError("Model not loaded")
        prediction = self.model.predict(multimodal_input)

        # Store prediction in DB
        db_pred = ModelPrediction(
            property_id=property_id,
            predicted_price=float(prediction["predicted_price"]),
            lower_bound=float(prediction["lower_bound"]),
            upper_bound=float(prediction["upper_bound"]),
            predicted_growth_12m=float(prediction.get("predicted_growth_12m", 0.0)),
            risk_score=float(prediction.get("risk_score", 0.5)),
            liquidity_score=float(prediction.get("liquidity_score", 0.5)),
            model_version=self.model_version,
        )
        db.add(db_pred)
        await db.commit()

        return {
            "property_id": property_id,
            "predicted_price": prediction["predicted_price"],
            "lower_bound": prediction["lower_bound"],
            "upper_bound": prediction["upper_bound"],
            "confidence": 0.85,
            "predicted_growth_12m": prediction.get("predicted_growth_12m", 0.0),
            "risk_score": prediction.get("risk_score", 0.5),
            "liquidity_score": prediction.get("liquidity_score", 0.5),
            "model_version": self.model_version,
            "created_at": datetime.utcnow(),
        }

    async def predict_raw(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict from raw inputs (no database lookup)
        
        Accepts: address, lat/lon, images, description, etc.
        """
        multimodal_input = self._prepare_raw_input(payload)

        # Run inference
        if self.model is None:
            raise ValueError("Model not loaded")
        prediction = self.model.predict(multimodal_input)

        return {
            "property_id": 0,  # No ID for raw predictions
            "predicted_price": prediction["predicted_price"],
            "lower_bound": prediction["lower_bound"],
            "upper_bound": prediction["upper_bound"],
            "confidence": 0.85,
            "predicted_growth_12m": prediction.get("predicted_growth_12m", 0.0),
            "risk_score": prediction.get("risk_score", 0.5),
            "liquidity_score": prediction.get("liquidity_score", 0.5),
            "model_version": self.model_version,
            "created_at": datetime.utcnow(),
        }

    async def predict_batch(self, property_ids: List[int], db: AsyncSession) -> Dict[str, Any]:
        """
        Batch predict for multiple properties
        
        Returns: predictions, successful count, failed count
        """
        predictions = []
        successful = 0
        failed = 0

        for prop_id in property_ids:
            try:
                pred = await self.predict_by_id(prop_id, db)
                predictions.append(pred)
                successful += 1
            except Exception as e:
                logger.warning(f"Failed to predict {prop_id}: {e}")
                failed += 1

        return {
            "predictions": predictions,
            "successful": successful,
            "failed": failed,
        }

    def _prepare_multimodal_input(self, prop: Property) -> Dict[str, Any]:
        """
        Prepare multimodal input from Property DB record
        
        Assembles: tabular, images, text, geo features
        """
        tabular = {
            "bedrooms": prop.bedrooms or 0,
            "bathrooms": prop.bathrooms or 0,
            "car_spaces": prop.car_spaces or 0,
            "building_age": prop.building_age or 0,
            "land_size_m2": prop.land_size_m2 or 0,
            "building_size_m2": prop.building_size_m2 or 0,
        }

        images = []
        if prop.images:
            images = [
                {
                    "url": img.image_url,
                    "embedding": img.image_embedding,
                    "room_type": img.room_type,
                }
                for img in prop.images[:5]  # First 5 images
            ]

        text = None
        if prop.listing_text:
            text = {
                "description": prop.listing_text.cleaned_description,
                "embedding": prop.listing_text.text_embedding,
            }

        geo = {}
        if prop.geo_features:
            geo = {
                "distance_to_cbd_km": prop.geo_features.distance_to_cbd_km or 0,
                "distance_to_station": prop.geo_features.nearest_train_distance or 0,
                "walkability_index": prop.geo_features.walkability_index or 0.5,
            }

        return {
            "tabular": tabular,
            "images": images,
            "text": text,
            "geo": geo,
            "location": {"latitude": prop.latitude, "longitude": prop.longitude},
        }

    def _prepare_raw_input(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare multimodal input from raw payload"""
        tabular = {
            "bedrooms": payload.get("bedrooms", 0),
            "bathrooms": payload.get("bathrooms", 0),
            "car_spaces": payload.get("car_spaces", 0),
            "building_age": payload.get("building_age", 0),
            "land_size_m2": payload.get("land_size_m2", 0),
            "building_size_m2": payload.get("building_size_m2", 0),
        }

        images = payload.get("images", [])
        text = payload.get("description", None)
        geo = {}

        return {
            "tabular": tabular,
            "images": images,
            "text": {"description": text} if text else None,
            "geo": geo,
            "location": {
                "latitude": payload.get("latitude"),
                "longitude": payload.get("longitude"),
            },
        }
