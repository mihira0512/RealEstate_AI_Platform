"""
Seed Database with Sample Data
Load initial test data for development
"""
import asyncio
import logging
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from services.api.app.db.models import (
    Base, Property, ListingText, GeoFeatures, POIFeatures,
    Demographics, TemporalMarketTrends, ModelPrediction
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/mhpp"


async def seed_database():
    """Seed database with sample data"""
    
    # Create engine
    engine = create_async_engine(DATABASE_URL, echo=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Sample properties
        properties = [
            Property(
                address="12 King St, Melbourne",
                suburb="Melbourne",
                city="Australia",
                state="VIC",
                postcode=3000,
                latitude=-37.8136,
                longitude=144.9631,
                bedrooms=3,
                bathrooms=2,
                car_spaces=1,
                land_size_m2=450,
                building_size_m2=250,
                building_age=45,
                property_type="house",
                sold_price=850000,
            ),
            Property(
                address="456 Collins St, Melbourne",
                suburb="Melbourne",
                city="Australia",
                state="VIC",
                postcode=3000,
                latitude=-37.8150,
                longitude=144.9733,
                bedrooms=2,
                bathrooms=2,
                car_spaces=1,
                land_size_m2=350,
                building_size_m2=200,
                building_age=30,
                property_type="apartment",
                sold_price=750000,
            ),
        ]
        
        session.add_all(properties)
        await session.flush()
        
        logger.info(f"Added {len(properties)} properties")
        
        # Sample geo features
        geo_features = [
            GeoFeatures(
                property_id=properties[0].property_id,
                h3_index="8828308291bffff",
                distance_to_cbd_km=0,
                nearest_school_distance=1.2,
                nearest_hospital_distance=0.8,
                nearest_train_distance=0.3,
                nearest_supermarket_distance=0.5,
                walkability_index=0.95,
                noise_level_score=0.4,
                crime_score=0.3,
                green_space_score=0.7,
            ),
            GeoFeatures(
                property_id=properties[1].property_id,
                h3_index="8828308291bffff",
                distance_to_cbd_km=0,
                nearest_school_distance=1.5,
                nearest_hospital_distance=1.0,
                nearest_train_distance=0.4,
                nearest_supermarket_distance=0.6,
                walkability_index=0.92,
                noise_level_score=0.5,
                crime_score=0.35,
                green_space_score=0.6,
            ),
        ]
        
        session.add_all(geo_features)
        logger.info(f"Added {len(geo_features)} geo features")
        
        # Sample POI features
        poi_features = [
            POIFeatures(
                property_id=properties[0].property_id,
                cafe_count=15,
                school_count=3,
                park_count=2,
                bus_stop_count=8,
                train_station_count=1,
                hospital_count=1,
                supermarket_count=3,
                nightlife_count=10,
            ),
            POIFeatures(
                property_id=properties[1].property_id,
                cafe_count=12,
                school_count=2,
                park_count=1,
                bus_stop_count=6,
                train_station_count=1,
                hospital_count=1,
                supermarket_count=2,
                nightlife_count=8,
            ),
        ]
        
        session.add_all(poi_features)
        logger.info(f"Added {len(poi_features)} POI features")
        
        # Sample demographics
        demographics = [
            Demographics(
                suburb="Melbourne",
                median_income=95000,
                median_age=35,
                education_score=0.85,
                population_density=5000,
                employment_rate=0.92,
                families_percentage=0.35,
                renters_percentage=0.65,
            ),
        ]
        
        session.add_all(demographics)
        logger.info(f"Added {len(demographics)} demographic records")
        
        # Sample market trends
        trends = []
        base_date = datetime.now().replace(day=1)
        
        for i in range(24):
            month_date = base_date - timedelta(days=30*i)
            trends.append(
                TemporalMarketTrends(
                    suburb="Melbourne",
                    month=month_date.date(),
                    median_price=800000 + (i * 5000),
                    price_growth_12m=0.06,
                    sales_volume=45 + (i % 10),
                    demand_index=0.75,
                    listing_days_on_market=28,
                )
            )
        
        session.add_all(trends)
        logger.info(f"Added {len(trends)} market trends")
        
        # Sample predictions
        predictions = [
            ModelPrediction(
                property_id=properties[0].property_id,
                predicted_price=850000,
                lower_bound=722500,
                upper_bound=977500,
                predicted_growth_12m=0.06,
                risk_score=0.28,
                liquidity_score=0.72,
                model_version="1.0.0",
            ),
            ModelPrediction(
                property_id=properties[1].property_id,
                predicted_price=750000,
                lower_bound=637500,
                upper_bound=862500,
                predicted_growth_12m=0.05,
                risk_score=0.25,
                liquidity_score=0.70,
                model_version="1.0.0",
            ),
        ]
        
        session.add_all(predictions)
        logger.info(f"Added {len(predictions)} predictions")
        
        # Commit
        await session.commit()
        logger.info("Database seeded successfully!")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
