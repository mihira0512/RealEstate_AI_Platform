# Data Schema Documentation

## Database Schema

### Core Tables

#### properties
Stores property information and metadata.

```sql
CREATE TABLE properties (
  property_id SERIAL PRIMARY KEY,
  address VARCHAR(255) NOT NULL,
  suburb VARCHAR(100) NOT NULL,
  city VARCHAR(100) DEFAULT 'Australia',
  state VARCHAR(10) NOT NULL,
  postcode INT NOT NULL,
  latitude FLOAT NOT NULL,
  longitude FLOAT NOT NULL,
  land_size_m2 FLOAT,
  building_size_m2 FLOAT,
  bedrooms INT,
  bathrooms INT,
  car_spaces INT,
  building_age INT,
  property_type VARCHAR(50) DEFAULT 'house',
  condition_score FLOAT,
  last_sold_date DATE,
  sold_price FLOAT,
  is_new_development BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_suburb ON properties(suburb);
CREATE INDEX idx_postcode ON properties(postcode);
CREATE INDEX idx_created_at ON properties(created_at);
```

#### listing_text
Stores property descriptions and text embeddings.

```sql
CREATE TABLE listing_text (
  id SERIAL PRIMARY KEY,
  property_id INT NOT NULL REFERENCES properties(property_id),
  raw_description TEXT,
  cleaned_description TEXT,
  text_embedding VECTOR(768),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_property_id_text ON listing_text(property_id);
```

#### property_images
Stores image data and visual embeddings.

```sql
CREATE TABLE property_images (
  image_id SERIAL PRIMARY KEY,
  property_id INT NOT NULL REFERENCES properties(property_id),
  image_url VARCHAR(500) NOT NULL,
  image_embedding VECTOR(1024),
  room_type VARCHAR(50),
  quality_score FLOAT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_property_id_img ON property_images(property_id);
```

#### geo_features
Geographic and POI features.

```sql
CREATE TABLE geo_features (
  geo_id SERIAL PRIMARY KEY,
  property_id INT UNIQUE NOT NULL REFERENCES properties(property_id),
  h3_index VARCHAR(50),
  distance_to_cbd_km FLOAT,
  nearest_school_distance FLOAT,
  nearest_hospital_distance FLOAT,
  nearest_train_distance FLOAT,
  nearest_supermarket_distance FLOAT,
  walkability_index FLOAT,
  noise_level_score FLOAT,
  crime_score FLOAT,
  green_space_score FLOAT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_h3_index ON geo_features(h3_index);
```

#### poi_features
POI counts within various radii.

```sql
CREATE TABLE poi_features (
  id SERIAL PRIMARY KEY,
  property_id INT UNIQUE NOT NULL REFERENCES properties(property_id),
  cafe_count INT DEFAULT 0,
  school_count INT DEFAULT 0,
  park_count INT DEFAULT 0,
  bus_stop_count INT DEFAULT 0,
  train_station_count INT DEFAULT 0,
  hospital_count INT DEFAULT 0,
  supermarket_count INT DEFAULT 0,
  nightlife_count INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### demographics
Suburb-level demographic information.

```sql
CREATE TABLE demographics (
  demo_id SERIAL PRIMARY KEY,
  suburb VARCHAR(100) UNIQUE NOT NULL,
  median_income FLOAT,
  median_age FLOAT,
  education_score FLOAT,
  population_density FLOAT,
  employment_rate FLOAT,
  families_percentage FLOAT,
  renters_percentage FLOAT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_suburb_demo ON demographics(suburb);
```

#### temporal_market_trends
Monthly market trends by suburb.

```sql
CREATE TABLE temporal_market_trends (
  trend_id SERIAL PRIMARY KEY,
  suburb VARCHAR(100) NOT NULL,
  month DATE NOT NULL,
  median_price FLOAT NOT NULL,
  price_growth_12m FLOAT,
  sales_volume INT,
  demand_index FLOAT,
  listing_days_on_market FLOAT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_suburb_month ON temporal_market_trends(suburb, month);
```

#### model_predictions
Model predictions with version tracking.

```sql
CREATE TABLE model_predictions (
  prediction_id SERIAL PRIMARY KEY,
  property_id INT NOT NULL REFERENCES properties(property_id),
  predicted_price FLOAT NOT NULL,
  lower_bound FLOAT,
  upper_bound FLOAT,
  predicted_growth_12m FLOAT,
  risk_score FLOAT,
  liquidity_score FLOAT,
  model_version VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_property_pred ON model_predictions(property_id);
CREATE INDEX idx_model_version ON model_predictions(model_version);
```

#### users
User accounts for API access.

```sql
CREATE TABLE users (
  user_id SERIAL PRIMARY KEY,
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  is_active BOOLEAN DEFAULT true,
  is_admin BOOLEAN DEFAULT false,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_email ON users(email);
```

## Data Types

### Embeddings (VECTOR)
- Image embeddings: VECTOR(1024) - ViT or EfficientNet output
- Text embeddings: VECTOR(768) - Sentence-BERT output

### Geometry
Uses PostGIS for geographic queries:
- Spatial indexes on latitude/longitude
- H3 hexagon indexing for grid-based aggregation

## Relationships

```
properties (1) ─┬─ (1) listing_text
                ├─ (n) property_images
                ├─ (1) geo_features
                ├─ (n) model_predictions
                └─ POIs via geo_features

geo_features ─ (n) poi_features

properties (n) ─ (1) demographics (via suburb)
properties (n) ─ (n) temporal_market_trends (via suburb/month)
```

## Indexes Strategy

1. **Lookup Indexes**:
   - `properties(suburb, postcode)` - Fast suburb/area queries
   - `model_predictions(property_id, model_version)` - Latest predictions

2. **Time-Series Indexes**:
   - `temporal_market_trends(suburb, month)` - Historical analysis
   - `properties(created_at)` - Recent listings

3. **Spatial Indexes**:
   - `geo_features(h3_index)` - H3 grid queries
   - GiST index on lat/lon for radius queries

## Partition Strategy (Future)

For production scale (millions of properties):
- Partition `temporal_market_trends` by month
- Partition `property_images` by property_id range
- Partition `model_predictions` by creation date
