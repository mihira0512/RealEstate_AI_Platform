"""
Geographic Utilities
POI queries, H3 indexing, distance calculations
"""
import logging
from typing import Dict, Any, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import math

logger = logging.getLogger(__name__)


class GeoUtils:
    """Geographic feature utilities"""

    async def get_features_for_property(self, property_id: int, db: AsyncSession) -> Dict[str, Any]:
        """Get all geo features for a property"""
        from app.db.models import Property, GeoFeatures

        result = await db.execute(
            select(Property).where(Property.property_id == property_id)
        )
        prop = result.scalars().first()

        if not prop:
            raise ValueError(f"Property {property_id} not found")

        if not prop.geo_features:
            raise ValueError(f"No geo features for property {property_id}")

        geo = prop.geo_features
        return {
            "latitude": prop.latitude,
            "longitude": prop.longitude,
            "h3_index": geo.h3_index,
            "distance_to_cbd_km": geo.distance_to_cbd_km or 0,
            "nearest_school_distance": geo.nearest_school_distance or 0,
            "nearest_hospital_distance": geo.nearest_hospital_distance or 0,
            "nearest_train_distance": geo.nearest_train_distance or 0,
            "nearest_supermarket_distance": geo.nearest_supermarket_distance or 0,
            "walkability_index": geo.walkability_index or 0.5,
            "noise_level_score": geo.noise_level_score or 0.5,
            "crime_score": geo.crime_score or 0.5,
            "green_space_score": geo.green_space_score or 0.5,
            "nearby_pois": [],
        }

    async def get_nearby_pois(self, lat: float, lon: float, radius_km: float, db: AsyncSession) -> Dict[str, Any]:
        """Get nearby POIs"""
        # Mock implementation
        return {
            "latitude": lat,
            "longitude": lon,
            "radius_km": radius_km,
            "pois": [
                {"type": "school", "name": "Example Primary", "distance_m": 450},
                {"type": "cafe", "name": "Local Coffee", "distance_m": 250},
                {"type": "park", "name": "Central Park", "distance_m": 800},
            ],
            "count": 3,
        }

    async def get_properties_in_h3(self, h3_index: str, db: AsyncSession) -> List[Dict[str, Any]]:
        """Get all properties in H3 hexagon"""
        from app.db.models import Property, GeoFeatures

        query = select(Property).join(GeoFeatures).where(
            GeoFeatures.h3_index == h3_index
        ).limit(100)

        result = await db.execute(query)
        properties = result.scalars().all()

        return [
            {
                "property_id": p.property_id,
                "address": p.address,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "sold_price": p.sold_price,
            }
            for p in properties
        ]

    async def get_suburb_heatmap(self, suburb: str, db: AsyncSession) -> Dict[str, Any]:
        """Get price heatmap for suburb"""
        from app.db.models import Property, ModelPrediction
        from sqlalchemy import func, desc

        # Get latest predictions for suburb
        query = select(
            Property.latitude,
            Property.longitude,
            func.avg(ModelPrediction.predicted_price).label("avg_price"),
        ).join(ModelPrediction).where(
            Property.suburb == suburb
        ).group_by(
            Property.latitude, Property.longitude
        ).limit(500)

        result = await db.execute(query)
        points = result.all()

        heatmap_data = [
            {"lat": p[0], "lon": p[1], "price": p[2]}
            for p in points
        ]

        return {
            "suburb": suburb,
            "heatmap": heatmap_data,
            "point_count": len(heatmap_data),
        }

    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates in km"""
        R = 6371  # Earth radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
