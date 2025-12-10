"""
Pydantic Schemas for Request/Response Validation
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


# ==== PROPERTY SCHEMAS ====

class PropertyBase(BaseModel):
    """Base property information"""
    address: str
    suburb: str
    city: str = "Australia"
    state: str
    postcode: int
    latitude: float
    longitude: float
    land_size_m2: Optional[float] = None
    building_size_m2: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    car_spaces: Optional[int] = None
    building_age: Optional[int] = None
    property_type: str = "house"
    condition_score: Optional[float] = None
    sold_price: Optional[float] = None


class PropertyCreate(PropertyBase):
    """Schema for creating property"""
    pass


class PropertyUpdate(BaseModel):
    """Schema for updating property"""
    address: Optional[str] = None
    suburb: Optional[str] = None
    sold_price: Optional[float] = None


class PropertyResponse(PropertyBase):
    """Schema for property response"""
    property_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==== PREDICTION SCHEMAS ====

class PredictionRequest(BaseModel):
    """Single property prediction request"""
    property_id: int


class PredictionRawRequest(BaseModel):
    """Prediction from raw inputs"""
    address: Optional[str] = None
    latitude: float
    longitude: float
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    land_size_m2: Optional[float] = None
    building_size_m2: Optional[float] = None
    images: Optional[List[str]] = None  # Base64 or URLs
    description: Optional[str] = None
    building_age: Optional[int] = None
    property_type: str = "house"


class PredictionBatchRequest(BaseModel):
    """Batch prediction request"""
    property_ids: List[int]


class PredictionResponse(BaseModel):
    """Prediction output"""
    property_id: int
    predicted_price: float
    lower_bound: float
    upper_bound: float
    confidence: float = Field(0.85, description="Confidence interval")
    predicted_growth_12m: float
    risk_score: float = Field(0.0, ge=0.0, le=1.0)
    liquidity_score: float = Field(0.0, ge=0.0, le=1.0)
    model_version: str
    created_at: datetime


class PredictionBatchResponse(BaseModel):
    """Batch prediction response"""
    predictions: List[PredictionResponse]
    total: int
    successful: int
    failed: int


# ==== EXPLAINABILITY SCHEMAS ====

class FeatureImpact(BaseModel):
    """Feature impact for SHAP"""
    feature_name: str
    impact_value: float
    direction: str = "positive"  # positive or negative


class ExplainabilityResponse(BaseModel):
    """Explainability for a property"""
    property_id: int
    top_features: List[FeatureImpact]
    feature_importance_chart: Optional[str] = None  # Chart URL/path
    image_heatmap: Optional[str] = None  # Grad-CAM heatmap
    text_attention: Optional[List[Dict[str, Any]]] = None
    geo_influence_map: Optional[str] = None
    market_contribution: Optional[Dict[str, float]] = None


# ==== GEO SCHEMAS ====

class POIFeature(BaseModel):
    """POI feature response"""
    type: str
    name: str
    distance_m: float
    latitude: float
    longitude: float


class GeoFeaturesResponse(BaseModel):
    """Geographic features response"""
    latitude: float
    longitude: float
    h3_index: str
    distance_to_cbd_km: float
    nearest_school_distance: float
    nearest_hospital_distance: float
    nearest_train_distance: float
    nearest_supermarket_distance: float
    walkability_index: float = Field(0.5, ge=0.0, le=1.0)
    noise_level_score: float = Field(0.5, ge=0.0, le=1.0)
    crime_score: float = Field(0.5, ge=0.0, le=1.0)
    green_space_score: float = Field(0.5, ge=0.0, le=1.0)
    nearby_pois: Optional[List[POIFeature]] = None


class NearbyRequest(BaseModel):
    """Nearby query request"""
    latitude: float
    longitude: float
    radius_km: float = Field(1.0, ge=0.1, le=10.0)


# ==== MARKET SCHEMAS ====

class MarketTrendResponse(BaseModel):
    """Market trend data"""
    suburb: str
    month: str  # YYYY-MM format
    median_price: float
    price_growth_12m: float
    sales_volume: int
    demand_index: float


class MarketForecastResponse(BaseModel):
    """Market forecast"""
    suburb: str
    forecast_month: str
    predicted_median_price: float
    growth_forecast: float
    confidence_interval: tuple = (0.05, 0.95)


# ==== PORTFOLIO SCHEMAS ====

class PortfolioProperty(BaseModel):
    """Property in portfolio"""
    property_id: int
    purchase_price: float
    purchase_date: str  # YYYY-MM-DD


class PortfolioSimulationRequest(BaseModel):
    """Portfolio simulation request"""
    properties: List[PortfolioProperty]
    holding_period_years: int = 5
    scenario: str = "baseline"  # baseline, bull, bear


class PortfolioSimulationResponse(BaseModel):
    """Portfolio simulation results"""
    total_invested: float
    projected_value: float
    roi_percentage: float
    annual_return: float
    properties_analysis: List[Dict[str, Any]]
    risk_metrics: Dict[str, float]


# ==== METRICS SCHEMAS ====

class ModelMetrics(BaseModel):
    """Model performance metrics"""
    rmse: float
    mae: float
    r_squared: float
    mape: float


class MetricsResponse(BaseModel):
    """Metrics dashboard response"""
    model_version: str
    metrics: ModelMetrics
    timestamp: datetime
    data_points: int
