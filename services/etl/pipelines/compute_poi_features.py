"""
ETL Pipeline Module 6: Compute POI Features
Extracts Points of Interest and vicinity metrics using OpenStreetMap data
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
import json

try:
    import osmnx as ox
    OSMNX_AVAILABLE = True
except ImportError:
    OSMNX_AVAILABLE = False

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class POIExtractor:
    """Extract Points of Interest from OpenStreetMap"""
    
    # POI categories
    POI_CATEGORIES = {
        'cafes': ['amenity=cafe'],
        'restaurants': ['amenity=restaurant'],
        'schools': ['amenity=school', 'amenity=university'],
        'hospitals': ['amenity=hospital', 'amenity=clinic'],
        'parks': ['leisure=park', 'leisure=playground'],
        'public_transport': ['amenity=bus_station', 'amenity=ferry_terminal', 'railway=station'],
        'shops': ['shop=supermarket', 'shop=mall'],
        'libraries': ['amenity=library'],
        'fitness': ['leisure=fitness_centre', 'sport=gym']
    }
    
    def __init__(self, use_osmnx: bool = True):
        """Initialize POI extractor"""
        self.use_osmnx = use_osmnx and OSMNX_AVAILABLE
        if not self.use_osmnx:
            logger.warning("⚠ OSMnx not available, will use mock POI counts")
    
    def get_pois_within_radius(
        self,
        latitude: float,
        longitude: float,
        radius_m: int = 1000,
        categories: Optional[Dict[str, List[str]]] = None
    ) -> Dict[str, int]:
        """Get POI counts within radius"""
        if categories is None:
            categories = self.POI_CATEGORIES
        
        pois = {}
        
        try:
            if not self.use_osmnx:
                # Return mock data for testing
                return {k: np.random.randint(0, 10) for k in categories.keys()}
            
            # Get bounding box around point
            dist_lat = radius_m / 111000  # approximate km per degree latitude
            dist_lon = radius_m / (111000 * np.cos(np.radians(latitude)))
            
            bbox = (
                latitude - dist_lat,
                latitude + dist_lat,
                longitude - dist_lon,
                longitude + dist_lon
            )
            
            # Get POIs from OSM
            for category_name, tags in categories.items():
                try:
                    count = 0
                    for tag in tags:
                        gdf = ox.features_from_bbox(
                            bbox[2], bbox[3], bbox[0], bbox[1],
                            tags={tag.split('=')[0]: tag.split('=')[1]}
                        )
                        count += len(gdf)
                    pois[category_name] = count
                except Exception as e:
                    logger.debug(f"Error getting POIs for {category_name}: {e}")
                    pois[category_name] = 0
                
        except Exception as e:
            logger.debug(f"Error extracting POIs: {e}")
            pois = {k: 0 for k in categories.keys()}
        
        return pois
    
    def compute_poi_density(self, pois: Dict[str, int], radius_m: int = 1000) -> Dict[str, float]:
        """Compute POI density (count per km²)"""
        area_km2 = np.pi * (radius_m / 1000) ** 2
        return {k: v / area_km2 if area_km2 > 0 else 0 for k, v in pois.items()}


class POIProcessor:
    """Process property POI features"""
    
    def __init__(self):
        """Initialize POI processor"""
        self.extractor = POIExtractor()
    
    def compute_poi_features(
        self,
        df: pd.DataFrame,
        lat_col: str = "latitude",
        lon_col: str = "longitude",
        radius_m: int = 1000
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Compute POI features for properties
        
        Args:
            df: Input dataframe with coordinates
            lat_col: Latitude column
            lon_col: Longitude column
            radius_m: Search radius in meters
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("COMPUTING POI FEATURES")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "valid_coordinates": 0,
            "poi_categories": list(self.extractor.POI_CATEGORIES.keys()),
            "search_radius_m": radius_m
        }
        
        if lat_col not in df.columns or lon_col not in df.columns:
            logger.error(f"Missing required columns")
            return df, report
        
        # Count valid
        valid = ~(df[lat_col].isna() | df[lon_col].isna())
        report["valid_coordinates"] = valid.sum()
        
        logger.info(f"→ Processing {report['valid_coordinates']} locations...")
        
        # Extract POIs for each location
        poi_results = []
        for idx, row in df[valid].iterrows():
            pois = self.extractor.get_pois_within_radius(
                row[lat_col],
                row[lon_col],
                radius_m=radius_m
            )
            poi_results.append(pois)
        
        # Create POI columns
        for category in self.extractor.POI_CATEGORIES.keys():
            df[f'poi_{category}'] = 0
        
        # Fill in POI data for valid coordinates
        valid_indices = df[valid].index
        for i, idx in enumerate(valid_indices):
            for category, count in poi_results[i].items():
                df.loc[idx, f'poi_{category}'] = count
        
        # Compute total POI score
        poi_cols = [f'poi_{cat}' for cat in self.extractor.POI_CATEGORIES.keys()]
        df['poi_total_count'] = df[poi_cols].sum(axis=1)
        df['poi_diversity'] = (df[poi_cols] > 0).sum(axis=1)
        
        logger.info(f"✓ POI FEATURES COMPUTED")
        logger.info(f"  - Categories: {len(self.extractor.POI_CATEGORIES)}")
        logger.info(f"  - Radius: {radius_m}m")
        
        return df, report


def run_poi_features_pipeline(
    df: pd.DataFrame,
    lat_col: str = "latitude",
    lon_col: str = "longitude",
    radius_m: int = 1000
) -> Tuple[pd.DataFrame, Dict]:
    """Execute POI features pipeline"""
    processor = POIProcessor()
    processed_df, report = processor.compute_poi_features(df, lat_col, lon_col, radius_m)
    
    logger.info("=" * 60)
    logger.info("POI FEATURES PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "latitude": [-37.8136, -37.7953, -37.8020],
        "longitude": [144.9631, 144.9778, 144.9534]
    })
    
    processed_df, report = run_poi_features_pipeline(example_df)
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
