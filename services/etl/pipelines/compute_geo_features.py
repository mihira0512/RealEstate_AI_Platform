"""
ETL Pipeline Module 5: Compute Geo Features
Generates spatial features using H3 hexagonal indexing and geographic calculations
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
import json
from datetime import datetime

try:
    import h3
    H3_AVAILABLE = True
except ImportError:
    H3_AVAILABLE = False

try:
    from geopy.distance import geodesic
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class GeoFeatureComputer:
    """Compute geographic features from coordinates"""
    
    # H3 configuration
    H3_RESOLUTION = 10  # ~15m cells
    
    def __init__(self):
        """Initialize geo feature computer"""
        self.h3_available = H3_AVAILABLE
        self.geopy_available = GEOPY_AVAILABLE
        
        if not self.h3_available:
            logger.warning("⚠ h3 library not available")
        if not self.geopy_available:
            logger.warning("⚠ geopy library not available")
    
    def compute_h3_index(self, latitude: float, longitude: float) -> Optional[str]:
        """
        Compute H3 hexagonal index for a coordinate
        
        Args:
            latitude: Latitude
            longitude: Longitude
            
        Returns:
            str: H3 cell index or None
        """
        try:
            if not self.h3_available:
                return None
            
            if pd.isna(latitude) or pd.isna(longitude):
                return None
            
            h3_index = h3.geo_to_h3(latitude, longitude, self.H3_RESOLUTION)
            return h3_index
            
        except Exception as e:
            logger.debug(f"Error computing H3 index for ({latitude}, {longitude}): {e}")
            return None
    
    def compute_h3_parent(self, h3_index: str, parent_resolution: int = 8) -> Optional[str]:
        """
        Get parent H3 index at coarser resolution
        
        Args:
            h3_index: H3 cell index
            parent_resolution: Resolution of parent cell
            
        Returns:
            str: Parent H3 index
        """
        try:
            if not self.h3_available or not h3_index:
                return None
            
            parent = h3.h3_to_parent(h3_index, parent_resolution)
            return parent
            
        except Exception as e:
            logger.debug(f"Error getting H3 parent: {e}")
            return None
    
    def compute_distance_to_point(
        self,
        latitude: float,
        longitude: float,
        ref_lat: float,
        ref_lon: float
    ) -> Optional[float]:
        """
        Compute distance to reference point (in km)
        
        Args:
            latitude: Point latitude
            longitude: Point longitude
            ref_lat: Reference point latitude
            ref_lon: Reference point longitude
            
        Returns:
            float: Distance in kilometers
        """
        try:
            if not self.geopy_available:
                # Use simple haversine approximation
                lat1, lon1 = np.radians(latitude), np.radians(longitude)
                lat2, lon2 = np.radians(ref_lat), np.radians(ref_lon)
                dlat = lat2 - lat1
                dlon = lon2 - lon1
                a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
                c = 2 * np.arcsin(np.sqrt(a))
                r = 6371  # Earth radius in km
                return c * r
            
            # Use geopy for more accurate calculation
            coords1 = (latitude, longitude)
            coords2 = (ref_lat, ref_lon)
            distance = geodesic(coords1, coords2).kilometers
            return distance
            
        except Exception as e:
            logger.debug(f"Error computing distance: {e}")
            return None
    
    def compute_bearing_to_point(
        self,
        latitude: float,
        longitude: float,
        ref_lat: float,
        ref_lon: float
    ) -> Optional[float]:
        """
        Compute bearing to reference point (in degrees)
        
        Args:
            latitude: Point latitude
            longitude: Point longitude
            ref_lat: Reference latitude
            ref_lon: Reference longitude
            
        Returns:
            float: Bearing in degrees (0-360)
        """
        try:
            lat1 = np.radians(latitude)
            lon1 = np.radians(longitude)
            lat2 = np.radians(ref_lat)
            lon2 = np.radians(ref_lon)
            
            dlon = lon2 - lon1
            y = np.sin(dlon) * np.cos(lat2)
            x = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(dlon)
            bearing = np.degrees(np.arctan2(y, x))
            bearing = (bearing + 360) % 360
            
            return bearing
            
        except Exception as e:
            logger.debug(f"Error computing bearing: {e}")
            return None
    
    def compute_grid_cell(self, latitude: float, longitude: float, cell_size: float = 0.01) -> str:
        """
        Compute grid cell coordinates (simpler than H3)
        
        Args:
            latitude: Latitude
            longitude: Longitude
            cell_size: Size of grid cell in degrees
            
        Returns:
            str: Grid cell identifier
        """
        try:
            if pd.isna(latitude) or pd.isna(longitude):
                return "unknown"
            
            grid_lat = int(latitude / cell_size) * cell_size
            grid_lon = int(longitude / cell_size) * cell_size
            
            return f"{grid_lat:.2f}_{grid_lon:.2f}"
            
        except Exception as e:
            logger.debug(f"Error computing grid cell: {e}")
            return "unknown"
    
    def compute_all_geo_features(
        self,
        df: pd.DataFrame,
        lat_col: str = "latitude",
        lon_col: str = "longitude"
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Compute all geographic features
        
        Args:
            df: Input dataframe with latitude/longitude
            lat_col: Name of latitude column
            lon_col: Name of longitude column
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("COMPUTING GEOGRAPHIC FEATURES")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "valid_coordinates": 0,
            "features_computed": []
        }
        
        # Validate columns
        if lat_col not in df.columns or lon_col not in df.columns:
            logger.error(f"Missing required columns: {lat_col}, {lon_col}")
            return df, report
        
        # Count valid coordinates
        valid = ~(df[lat_col].isna() | df[lon_col].isna())
        report["valid_coordinates"] = valid.sum()
        
        logger.info(f"✓ Found {report['valid_coordinates']} valid coordinates")
        
        # Compute H3 index
        logger.info(f"→ Computing H3 hexagonal indices...")
        df['h3_index'] = df.apply(
            lambda row: self.compute_h3_index(row[lat_col], row[lon_col]),
            axis=1
        )
        df['h3_parent'] = df['h3_index'].apply(lambda x: self.compute_h3_parent(x))
        report["features_computed"].append("h3_index")
        report["features_computed"].append("h3_parent")
        
        # Compute grid cell
        logger.info(f"→ Computing grid cells...")
        df['grid_cell'] = df.apply(
            lambda row: self.compute_grid_cell(row[lat_col], row[lon_col]),
            axis=1
        )
        report["features_computed"].append("grid_cell")
        
        # Compute distance to city center (example: CBD)
        # Using Australian CBD coordinates as example
        cbd_lat, cbd_lon = -37.8136, 144.9631  # Melbourne CBD
        logger.info(f"→ Computing distance to CBD...")
        df['distance_to_cbd'] = df.apply(
            lambda row: self.compute_distance_to_point(
                row[lat_col], row[lon_col], cbd_lat, cbd_lon
            ),
            axis=1
        )
        df['bearing_to_cbd'] = df.apply(
            lambda row: self.compute_bearing_to_point(
                row[lat_col], row[lon_col], cbd_lat, cbd_lon
            ),
            axis=1
        )
        report["features_computed"].append("distance_to_cbd")
        report["features_computed"].append("bearing_to_cbd")
        
        logger.info(f"✓ GEO FEATURES COMPUTED")
        logger.info(f"  - Features: {', '.join(report['features_computed'])}")
        
        return df, report


def run_geo_features_pipeline(
    df: pd.DataFrame,
    lat_col: str = "latitude",
    lon_col: str = "longitude"
) -> Tuple[pd.DataFrame, Dict]:
    """
    Execute geo features pipeline
    
    Args:
        df: Input dataframe
        lat_col: Latitude column name
        lon_col: Longitude column name
        
    Returns:
        Tuple: (processed_df, report)
    """
    computer = GeoFeatureComputer()
    processed_df, report = computer.compute_all_geo_features(df, lat_col, lon_col)
    
    logger.info("=" * 60)
    logger.info("GEO FEATURES PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    # Example usage
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "latitude": [-37.8136, -37.7953, -37.8020],
        "longitude": [144.9631, 144.9778, 144.9534]
    })
    
    processed_df, report = run_geo_features_pipeline(example_df)
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nNew columns: {[col for col in processed_df.columns if col not in example_df.columns]}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
