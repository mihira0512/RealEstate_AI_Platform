"""
Geographic & POI Endpoints
Nearby features, geo queries
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.schemas.schemas import GeoFeaturesResponse, NearbyRequest
from app.db.base import get_db
from app.utils.geo_utils import GeoUtils

logger = logging.getLogger(__name__)
router = APIRouter()
geo_utils = GeoUtils()


@router.get("/geo/features/{property_id}", response_model=GeoFeaturesResponse)
async def get_geo_features(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get geographic features for a property"""
    try:
        features = await geo_utils.get_features_for_property(property_id, db)
        return features
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Geo features error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/geo/nearby", response_model=dict)
async def get_nearby(request: NearbyRequest, db: AsyncSession = Depends(get_db)):
    """
    Get nearby POIs and properties
    
    - **latitude**: Latitude coordinate
    - **longitude**: Longitude coordinate
    - **radius_km**: Search radius (0.1 - 10 km)
    """
    try:
        nearby = await geo_utils.get_nearby_pois(
            request.latitude,
            request.longitude,
            request.radius_km,
            db
        )
        return nearby
    except Exception as e:
        logger.error(f"Nearby error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/geo/h3/{h3_index}")
async def get_by_h3_index(h3_index: str, db: AsyncSession = Depends(get_db)):
    """Get properties within an H3 hexagon"""
    try:
        properties = await geo_utils.get_properties_in_h3(h3_index, db)
        return {
            "h3_index": h3_index,
            "properties": properties,
            "count": len(properties),
        }
    except Exception as e:
        logger.error(f"H3 query error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/geo/heatmap/{suburb}")
async def get_price_heatmap(suburb: str, db: AsyncSession = Depends(get_db)):
    """Get price heatmap data for a suburb"""
    try:
        heatmap_data = await geo_utils.get_suburb_heatmap(suburb, db)
        return heatmap_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Heatmap error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
