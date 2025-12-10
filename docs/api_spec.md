"""
API Documentation and Specification
Complete OpenAPI spec for MHPP-Upgrade API
"""

# MHPP-Upgrade API Specification

## Overview
RESTful API for multimodal real estate price prediction, explainability, and portfolio analysis.

**Base URL**: `http://localhost:8000/api/v1`

## Authentication
- JWT Bearer tokens (optional, configurable)
- API key support available
- Rate limiting: 100 requests per minute

## Endpoints

### 1. Predictions

#### POST /predict
Single property prediction by ID.

**Request**:
```json
{
  "property_id": 12345
}
```

**Response**:
```json
{
  "property_id": 12345,
  "predicted_price": 850000,
  "lower_bound": 722500,
  "upper_bound": 977500,
  "confidence": 0.85,
  "predicted_growth_12m": 0.06,
  "risk_score": 0.28,
  "liquidity_score": 0.72,
  "model_version": "1.0.0",
  "created_at": "2024-12-10T10:30:00Z"
}
```

#### POST /predict/raw
Predict from raw inputs without database lookup.

**Request**:
```json
{
  "address": "12 King St, Melbourne",
  "latitude": -37.8136,
  "longitude": 144.9631,
  "bedrooms": 3,
  "bathrooms": 2,
  "land_size_m2": 450,
  "images": ["base64_image_1", "base64_image_2"],
  "description": "Beautiful renovated home..."
}
```

#### POST /predict/batch
Bulk predictions (up to 1000 properties).

**Request**:
```json
{
  "property_ids": [1, 2, 3, 4, 5]
}
```

**Response**:
```json
{
  "predictions": [
    { ...prediction_object... }
  ],
  "total": 5,
  "successful": 5,
  "failed": 0
}
```

### 2. Explainability

#### GET /explain/{property_id}
Get model explainability for a property.

**Response**:
```json
{
  "property_id": 12345,
  "top_features": [
    {
      "feature_name": "distance_to_cbd_km",
      "impact_value": -52000,
      "direction": "negative"
    },
    {
      "feature_name": "bedrooms",
      "impact_value": 45000,
      "direction": "positive"
    }
  ],
  "image_heatmap": "/gradcam/property_12345.png",
  "text_attention": [
    {
      "phrase": "recently renovated",
      "weight": 0.32
    }
  ],
  "geo_influence_map": "/geo_influence/property_12345.geojson"
}
```

#### GET /explain/{property_id}/shap
Get SHAP force plot.

#### GET /explain/{property_id}/gradcam
Get Grad-CAM image heatmap.

### 3. Properties

#### GET /property/{property_id}
Get property details.

**Response**:
```json
{
  "property_id": 12345,
  "address": "12 King St",
  "suburb": "Melbourne",
  "bedrooms": 3,
  "bathrooms": 2,
  "land_size_m2": 450,
  "latitude": -37.8136,
  "longitude": 144.9631,
  "sold_price": 800000,
  "created_at": "2024-12-01T00:00:00Z"
}
```

#### GET /property/search
Search properties by suburb.

**Query Parameters**:
- `suburb`: Suburb name (required)
- `city`: City name (default: Australia)
- `limit`: Results per page (default: 10)
- `offset`: Pagination offset (default: 0)

### 4. Market Intelligence

#### GET /market/trends/{suburb}
Get historical market trends for suburb.

**Query Parameters**:
- `months`: Number of months (default: 24)

**Response**:
```json
{
  "suburb": "Melbourne",
  "trends": [
    {
      "month": "2024-11",
      "median_price": 850000,
      "price_growth_12m": 0.06,
      "sales_volume": 45,
      "demand_index": 0.75
    }
  ]
}
```

#### GET /market/forecast/{suburb}
Get market forecast.

**Query Parameters**:
- `months_ahead`: Forecast horizon (default: 12)

#### GET /market/top-suburbs
Get top performing suburbs.

**Query Parameters**:
- `metric`: 'growth' | 'price' | 'volume' (default: growth)
- `limit`: Number of suburbs (default: 10)

### 5. Geographic Features

#### GET /geo/features/{property_id}
Get geographic features for property.

**Response**:
```json
{
  "latitude": -37.8136,
  "longitude": 144.9631,
  "distance_to_cbd_km": 5.2,
  "distance_to_station": 0.8,
  "walkability_index": 0.85,
  "crime_score": 0.35
}
```

#### POST /geo/nearby
Get nearby POIs.

**Request**:
```json
{
  "latitude": -37.8136,
  "longitude": 144.9631,
  "radius_km": 1.0
}
```

#### GET /geo/h3/{h3_index}
Get properties in H3 hexagon.

### 6. Portfolio Analysis

#### POST /portfolio/simulate
Simulate portfolio returns.

**Request**:
```json
{
  "properties": [
    {
      "property_id": 1,
      "purchase_price": 850000,
      "purchase_date": "2024-01-15"
    }
  ],
  "holding_period_years": 5,
  "scenario": "baseline"
}
```

**Response**:
```json
{
  "total_invested": 850000,
  "projected_value": 1068500,
  "roi_percentage": 25.7,
  "annual_return": 4.7,
  "properties_analysis": [...],
  "risk_metrics": {...}
}
```

#### GET /portfolio/risk-metrics
Calculate portfolio risk metrics.

#### GET /portfolio/optimization
Get property recommendations for budget.

**Query Parameters**:
- `budget`: Investment amount (required)
- `city`: Target city (default: Melbourne)

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "detail": "Property not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting
- Limit: 100 requests per minute per IP/API key
- Headers:
  - `X-RateLimit-Limit`: 100
  - `X-RateLimit-Remaining`: 99
  - `X-RateLimit-Reset`: 1702200660

## Versioning
- Current version: v1
- Endpoint prefix: `/api/v1`
