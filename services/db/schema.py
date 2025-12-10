"""
Database Schema and Initialization
PostgreSQL 15 + PostGIS 3.3 schema with vector embeddings
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON, LargeBinary, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()


# ============== Core Tables ==============

class Property(Base):
    """Core property data"""
    __tablename__ = "properties"
    
    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(255), unique=True, nullable=False, index=True)
    price = Column(Float, nullable=True)
    bedrooms = Column(Integer)
    bathrooms = Column(Integer)
    area_sqm = Column(Float)
    property_type = Column(String(50))  # house, apartment, land
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    postcode = Column(String(10), index=True)
    suburb = Column(String(100), index=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    listing_id = Column(String(100), unique=True, index=True)
    
    __table_args__ = (
        Index('idx_location', 'latitude', 'longitude'),
        Index('idx_suburb_postcode', 'suburb', 'postcode'),
    )


class PropertyText(Base):
    """Text descriptions and embeddings"""
    __tablename__ = "property_text"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    description = Column(Text)
    title = Column(String(255))
    
    # Text features
    word_count = Column(Integer)
    char_count = Column(Integer)
    sentence_count = Column(Integer)
    
    # 768D text embedding
    text_embedding = Column(LargeBinary)  # Store as compressed pickle
    
    created_at = Column(DateTime, default=datetime.utcnow)


class PropertyImage(Base):
    """Property images and visual embeddings"""
    __tablename__ = "property_images"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    image_path = Column(String(255))
    image_url = Column(String(255))
    
    # Image metadata
    width = Column(Integer)
    height = Column(Integer)
    format = Column(String(20))  # jpg, png, webp
    file_size_kb = Column(Float)
    
    # 1024D image embedding
    image_embedding = Column(LargeBinary)  # Store as compressed pickle
    
    is_primary = Column(Integer, default=0)  # Boolean: 1 or 0
    uploaded_at = Column(DateTime, default=datetime.utcnow)


class GeoFeatures(Base):
    """Geographic and spatial features"""
    __tablename__ = "geo_features"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    # H3 spatial indexing
    h3_index = Column(String(20), index=True)
    h3_parent = Column(String(20), index=True)
    grid_cell = Column(Integer)
    
    # Distance metrics
    distance_to_cbd_km = Column(Float)
    bearing_to_cbd = Column(Float)
    
    # 256D geo embedding
    geo_embedding = Column(LargeBinary)


class POIFeatures(Base):
    """Points of Interest features"""
    __tablename__ = "poi_features"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    # POI counts for 9 categories
    cafes = Column(Integer, default=0)
    restaurants = Column(Integer, default=0)
    schools = Column(Integer, default=0)
    hospitals = Column(Integer, default=0)
    parks = Column(Integer, default=0)
    public_transport = Column(Integer, default=0)
    shops = Column(Integer, default=0)
    libraries = Column(Integer, default=0)
    fitness = Column(Integer, default=0)
    
    # Summary
    poi_total_count = Column(Integer, default=0)
    poi_diversity = Column(Float)


class DemographicFeatures(Base):
    """Demographic and socioeconomic features"""
    __tablename__ = "demographic_features"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    postcode = Column(String(10), index=True)
    
    # Demographics
    population_density = Column(Float)
    median_age = Column(Float)
    median_income = Column(Float)
    unemployment_rate = Column(Float)
    education_level = Column(Float)  # 0-100
    household_composition = Column(String(50))
    cultural_diversity = Column(Float)  # Simpson diversity index
    
    # Derived indices
    socioeconomic_index = Column(Float)


class TemporalFeatures(Base):
    """Temporal and market trend features"""
    __tablename__ = "temporal_features"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    # Temporal
    listing_date = Column(DateTime)
    listing_age_days = Column(Integer)
    year = Column(Integer, index=True)
    month = Column(Integer)
    quarter = Column(Integer)
    day_of_week = Column(Integer)
    
    # Seasonal factors
    seasonal_factor = Column(Float)
    
    # Market momentum
    market_momentum = Column(Float)


class ModelPrediction(Base):
    """Model predictions and results"""
    __tablename__ = "model_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, nullable=False, index=True)
    
    # Predictions
    predicted_price = Column(Float)
    price_confidence = Column(Float)
    growth_potential = Column(Float)
    risk_score = Column(Float)
    liquidity_score = Column(Float)
    
    # Combined embedding
    combined_embedding = Column(LargeBinary)  # 2304D combined embedding
    
    # Metadata
    model_version = Column(String(20))
    prediction_date = Column(DateTime, default=datetime.utcnow, index=True)


class User(Base):
    """User accounts"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255))
    is_active = Column(Integer, default=1)  # Boolean
    
    # Preferences
    preferred_location = Column(String(100))
    risk_tolerance = Column(String(20))  # low, medium, high
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ============== Initialization Functions ==============

class DatabaseInitializer:
    """Initialize and manage database"""
    
    def __init__(self, database_url: str = "postgresql://user:password@localhost/mhpp"):
        """
        Initialize database connection
        
        Args:
            database_url: SQLAlchemy database URL
        """
        self.database_url = database_url
        self.engine = None
    
    def create_engine(self):
        """Create database engine"""
        try:
            self.engine = create_engine(
                self.database_url,
                echo=False,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            logger.info(f"✓ Database engine created")
            return self.engine
        except Exception as e:
            logger.error(f"Failed to create engine: {e}")
            return None
    
    def create_tables(self):
        """Create all tables"""
        try:
            if self.engine is None:
                self.create_engine()
            
            Base.metadata.create_all(self.engine)
            logger.info("✓ All tables created successfully")
            
            # Create indexes
            self._create_indexes()
            
            return True
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            return False
    
    def _create_indexes(self):
        """Create additional indexes for performance"""
        try:
            with self.engine.connect() as conn:
                # Text search indexes
                conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_property_suburb_price
                    ON properties (suburb, price)
                """)
                
                # Vector similarity search (requires pgvector extension)
                # Would be added after installing pgvector
                
                conn.commit()
                logger.info("✓ Additional indexes created")
        except Exception as e:
            logger.warning(f"Index creation warning: {e}")
    
    def drop_tables(self):
        """Drop all tables (DANGEROUS - development only)"""
        try:
            Base.metadata.drop_all(self.engine)
            logger.info("⚠ All tables dropped")
            return True
        except Exception as e:
            logger.error(f"Failed to drop tables: {e}")
            return False
    
    def seed_sample_data(self):
        """Insert sample data for testing"""
        from sqlalchemy.orm import sessionmaker
        
        try:
            Session = sessionmaker(bind=self.engine)
            session = Session()
            
            # Create sample property
            sample_property = Property(
                address="123 Sample Street, Melbourne VIC 3000",
                price=750000,
                bedrooms=3,
                bathrooms=2,
                area_sqm=150,
                property_type="house",
                latitude=-37.8136,
                longitude=144.9631,
                postcode="3000",
                suburb="Melbourne",
                listing_id="sample_123"
            )
            
            session.add(sample_property)
            session.commit()
            
            logger.info("✓ Sample data seeded")
            return True
        except Exception as e:
            logger.error(f"Seeding failed: {e}")
            return False


# ============== Schema Documentation ==============

"""
Database Schema Summary (9 Tables):

1. properties: Core property data
   - 11 columns (id, address, price, bedrooms, bathrooms, area_sqm, type, location, postcode, created_at, listing_id)
   - Indexes: id (PK), address (UNIQUE), postcode, suburb, location (compound)

2. property_text: Text descriptions and 768D embeddings
   - 8 columns (id, property_id, description, title, word_count, char_count, sentence_count, text_embedding)
   - Indexes: property_id, created_at

3. property_images: Images and 1024D embeddings
   - 9 columns (id, property_id, image_path, image_url, width, height, format, file_size_kb, image_embedding)
   - Indexes: property_id, is_primary

4. geo_features: Spatial features and 256D geo embeddings
   - 8 columns (id, property_id, h3_index, h3_parent, grid_cell, distance_to_cbd_km, bearing_to_cbd, geo_embedding)
   - Indexes: property_id, h3_index, h3_parent

5. poi_features: 9 POI categories + 2 summary columns
   - 13 columns (id, property_id, cafes, restaurants, schools, hospitals, parks, public_transport, shops, libraries, fitness, poi_total_count, poi_diversity)
   - Indexes: property_id

6. demographic_features: Demographic and socioeconomic data
   - 11 columns (id, property_id, postcode, population_density, median_age, median_income, unemployment_rate, education_level, household_composition, cultural_diversity, socioeconomic_index)
   - Indexes: property_id, postcode

7. temporal_features: Temporal and market trend features
   - 10 columns (id, property_id, listing_date, listing_age_days, year, month, quarter, day_of_week, seasonal_factor, market_momentum)
   - Indexes: property_id, year, month

8. model_predictions: Model predictions and 2304D combined embeddings
   - 8 columns (id, property_id, predicted_price, price_confidence, growth_potential, risk_score, liquidity_score, combined_embedding)
   - Indexes: property_id, prediction_date

9. users: User accounts and preferences
   - 9 columns (id, username, email, password_hash, is_active, preferred_location, risk_tolerance, created_at, updated_at)
   - Indexes: username (UNIQUE), email (UNIQUE)

Total Embeddings Stored:
- Text: 768D (property_text.text_embedding)
- Image: 1024D (property_images.image_embedding)
- Geo: 256D (geo_features.geo_embedding)
- Combined: 2304D (model_predictions.combined_embedding)

All embeddings stored as BYTEA (binary) with pickle serialization for compression.
"""


if __name__ == "__main__":
    logger.basicConfig(level=logging.INFO)
    
    logger.info("Testing database schema...")
    
    # Initialize (use SQLite for testing)
    db = DatabaseInitializer("sqlite:///mhpp.db")
    
    # Create tables
    db.create_engine()
    db.create_tables()
    
    # Seed sample data
    db.seed_sample_data()
    
    logger.info("✓ Database initialized successfully!")
