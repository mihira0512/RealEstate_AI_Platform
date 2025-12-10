"""
Property Information Endpoints
/property/{id}, property details, listings
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.schemas.schemas import PropertyResponse
from app.db.base import get_db
from app.db.models import Property

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/property/{property_id}", response_model=PropertyResponse)
async def get_property(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get property details by ID"""
    try:
        result = await db.execute(
            select(Property).where(Property.property_id == property_id)
        )
        property_obj = result.scalars().first()
        
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")
        
        return property_obj
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching property: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/property/search")
async def search_properties(
    suburb: str,
    city: str = "Australia",
    limit: int = 10,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """Search properties by suburb"""
    try:
        query = select(Property).where(
            (Property.suburb == suburb) & (Property.city == city)
        ).limit(limit).offset(offset)
        
        result = await db.execute(query)
        properties = result.scalars().all()
        
        return {
            "properties": properties,
            "count": len(properties),
            "limit": limit,
            "offset": offset,
        }
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail="Internal search error")


@router.get("/property/{property_id}/details")
async def get_property_details(property_id: int, db: AsyncSession = Depends(get_db)):
    """Get full property details with all modalities"""
    try:
        result = await db.execute(
            select(Property).where(Property.property_id == property_id)
        )
        property_obj = result.scalars().first()
        
        if not property_obj:
            raise HTTPException(status_code=404, detail="Property not found")
        
        return {
            "property": property_obj,
            "listing_text": property_obj.listing_text,
            "images": property_obj.images,
            "geo_features": property_obj.geo_features,
            "recent_predictions": property_obj.predictions[:5],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching property details: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
