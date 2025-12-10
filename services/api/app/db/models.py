"""
Database Models using SQLAlchemy ORM
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Date
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

# VECTOR type would require pgvector extension
# Using ARRAY as fallback for embeddings
try:
    from sqlalchemy.dialects.postgresql import VECTOR as PG_VECTOR
    VECTOR = PG_VECTOR
except ImportError:
    # Fallback: use Text for embeddings if VECTOR not available
    VECTOR = lambda dim: Text

Base = declarative_base()


class Property(Base):
    """Property base information table"""
    __tablename__ = "properties"

    property_id = Column(Integer, primary_key=True, index=True)
    address = Column(String(255), nullable=False)
    suburb = Column(String(100), nullable=False, index=True)
    city = Column(String(100), default="Australia")
    state = Column(String(10), nullable=False)
    postcode = Column(Integer, nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    land_size_m2 = Column(Float, nullable=True)
    building_size_m2 = Column(Float, nullable=True)
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Integer, nullable=True)
    car_spaces = Column(Integer, nullable=True)
    building_age = Column(Integer, nullable=True)
    property_type = Column(String(50), default="house")
    condition_score = Column(Float, nullable=True)
    last_sold_date = Column(Date, nullable=True)
    sold_price = Column(Float, nullable=True)
    is_new_development = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    listing_text = relationship("ListingText", back_populates="property", uselist=False)
    images = relationship("PropertyImage", back_populates="property")
    geo_features = relationship("GeoFeatures", back_populates="property", uselist=False)
    predictions = relationship("ModelPrediction", back_populates="property")


class ListingText(Base):
    """Text listings with embeddings"""
    __tablename__ = "listing_text"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.property_id"), nullable=False, index=True)
    raw_description = Column(Text, nullable=True)
    cleaned_description = Column(Text, nullable=True)
    text_embedding = Column(VECTOR(768), nullable=True)  # Sentence-BERT dimension
    created_at = Column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="listing_text")


class PropertyImage(Base):
    """Property images with visual embeddings"""
    __tablename__ = "property_images"

    image_id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.property_id"), nullable=False, index=True)
    image_url = Column(String(500), nullable=False)
    image_embedding = Column(VECTOR(1024), nullable=True)  # ViT or EfficientNet
    room_type = Column(String(50), nullable=True)  # bedroom, kitchen, exterior, etc.
    quality_score = Column(Float, nullable=True)  # AI-derived sharpness
    created_at = Column(DateTime, default=datetime.utcnow)

    property = relationship("Property", back_populates="images")


class GeoFeatures(Base):
    """Geographic and POI features"""
    __tablename__ = "geo_features"

    geo_id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.property_id"), nullable=False, unique=True, index=True)
    h3_index = Column(String(50), nullable=True)  # H3 hexagon index
    distance_to_cbd_km = Column(Float, nullable=True)
    nearest_school_distance = Column(Float, nullable=True)
    nearest_hospital_distance = Column(Float, nullable=True)
    nearest_train_distance = Column(Float, nullable=True)
    nearest_supermarket_distance = Column(Float, nullable=True)
    walkability_index = Column(Float, nullable=True)
    noise_level_score = Column(Float, nullable=True)
    crime_score = Column(Float, nullable=True)
    green_space_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    property = relationship("Property", back_populates="geo_features")


class POIFeatures(Base):
    """POI counts within various radius"""
    __tablename__ = "poi_features"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.property_id"), nullable=False, unique=True, index=True)
    cafe_count = Column(Integer, default=0)
    school_count = Column(Integer, default=0)
    park_count = Column(Integer, default=0)
    bus_stop_count = Column(Integer, default=0)
    train_station_count = Column(Integer, default=0)
    hospital_count = Column(Integer, default=0)
    supermarket_count = Column(Integer, default=0)
    nightlife_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class Demographics(Base):
    """Suburb-level demographics"""
    __tablename__ = "demographics"

    demo_id = Column(Integer, primary_key=True, index=True)
    suburb = Column(String(100), nullable=False, unique=True, index=True)
    median_income = Column(Float, nullable=True)
    median_age = Column(Float, nullable=True)
    education_score = Column(Float, nullable=True)
    population_density = Column(Float, nullable=True)
    employment_rate = Column(Float, nullable=True)
    families_percentage = Column(Float, nullable=True)
    renters_percentage = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class TemporalMarketTrends(Base):
    """Monthly market trends per suburb"""
    __tablename__ = "temporal_market_trends"

    trend_id = Column(Integer, primary_key=True, index=True)
    suburb = Column(String(100), nullable=False, index=True)
    month = Column(Date, nullable=False)
    median_price = Column(Float, nullable=False)
    price_growth_12m = Column(Float, nullable=True)
    sales_volume = Column(Integer, nullable=True)
    demand_index = Column(Float, nullable=True)
    listing_days_on_market = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ModelPrediction(Base):
    """Model predictions with versioning"""
    __tablename__ = "model_predictions"

    prediction_id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.property_id"), nullable=False, index=True)
    predicted_price = Column(Float, nullable=False)
    lower_bound = Column(Float, nullable=True)
    upper_bound = Column(Float, nullable=True)
    predicted_growth_12m = Column(Float, nullable=True)
    risk_score = Column(Float, nullable=True)
    liquidity_score = Column(Float, nullable=True)
    model_version = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    property = relationship("Property", back_populates="predictions")


class User(Base):
    """Users for API authentication"""
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
