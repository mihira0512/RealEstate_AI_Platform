"""
ETL Pipeline Module 8: Compute Temporal Features
Extracts temporal trends and time-based features
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
from datetime import datetime, timedelta
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class TemporalFeatureComputer:
    """Compute temporal and trend-based features"""
    
    def __init__(self):
        """Initialize temporal feature computer"""
        self.current_date = pd.Timestamp.now()
    
    def extract_date_features(self, date: pd.Timestamp) -> Dict[str, int]:
        """Extract features from a date"""
        if pd.isna(date):
            return {
                'year': 0,
                'month': 0,
                'quarter': 0,
                'day_of_week': 0,
                'day_of_year': 0,
                'week_of_year': 0,
                'is_weekend': 0
            }
        
        return {
            'year': date.year,
            'month': date.month,
            'quarter': date.quarter,
            'day_of_week': date.dayofweek,
            'day_of_year': date.dayofyear,
            'week_of_year': date.isocalendar().week,
            'is_weekend': 1 if date.dayofweek >= 5 else 0
        }
    
    def compute_age_in_days(self, date: pd.Timestamp) -> Optional[int]:
        """Compute days since a date"""
        try:
            if pd.isna(date):
                return None
            delta = self.current_date - date
            return delta.days
        except:
            return None
    
    def compute_seasonal_factor(self, month: int) -> float:
        """Compute seasonal multiplier (property market seasonality)"""
        # Real estate market typically peaks in spring (months 9-11 in AU)
        seasonal_factors = {
            1: 0.85, 2: 0.90, 3: 0.95, 4: 1.00,
            5: 1.02, 6: 1.05, 7: 1.08, 8: 1.10,
            9: 1.12, 10: 1.10, 11: 1.05, 12: 0.95
        }
        return seasonal_factors.get(month, 1.0)
    
    def compute_market_momentum(self, price_history: Optional[List[float]]) -> float:
        """Compute market momentum (0-1 scale)"""
        if not price_history or len(price_history) < 2:
            return 0.5
        
        try:
            # Calculate price appreciation rate
            returns = np.diff(price_history) / np.array(price_history[:-1])
            momentum = np.mean(returns) if len(returns) > 0 else 0
            # Normalize to 0-1 scale
            return min(max(momentum / 0.1 + 0.5, 0), 1)
        except:
            return 0.5


class TemporalFeatureProcessor:
    """Process temporal features for properties"""
    
    def __init__(self):
        """Initialize temporal processor"""
        self.computer = TemporalFeatureComputer()
    
    def compute_temporal_features(
        self,
        df: pd.DataFrame,
        created_date_col: Optional[str] = None,
        updated_date_col: Optional[str] = None
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Compute temporal features
        
        Args:
            df: Input dataframe
            created_date_col: Name of created date column
            updated_date_col: Name of updated date column
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("COMPUTING TEMPORAL FEATURES")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "with_created_dates": 0,
            "with_updated_dates": 0,
            "features_added": []
        }
        
        # Process created date if available
        if created_date_col and created_date_col in df.columns:
            logger.info(f"→ Processing {created_date_col}...")
            
            # Convert to datetime
            df[created_date_col] = pd.to_datetime(df[created_date_col], errors='coerce')
            
            # Extract date features
            date_features = df[created_date_col].apply(self.computer.extract_date_features)
            date_df = pd.DataFrame(list(date_features))
            
            for col in date_df.columns:
                df[f'created_{col}'] = date_df[col].values
                report["features_added"].append(f'created_{col}')
            
            # Age of listing
            df['listing_age_days'] = df[created_date_col].apply(
                self.computer.compute_age_in_days
            )
            df['listing_age_days'] = df['listing_age_days'].fillna(0)
            report["features_added"].append('listing_age_days')
            
            # Seasonal factor at time of listing
            df['listing_seasonal_factor'] = df[created_date_col].dt.month.apply(
                self.computer.compute_seasonal_factor
            )
            report["features_added"].append('listing_seasonal_factor')
            
            report["with_created_dates"] = df[created_date_col].notna().sum()
        
        # Process updated date if available
        if updated_date_col and updated_date_col in df.columns:
            logger.info(f"→ Processing {updated_date_col}...")
            
            df[updated_date_col] = pd.to_datetime(df[updated_date_col], errors='coerce')
            
            # Days since last update
            df['days_since_update'] = df[updated_date_col].apply(
                self.computer.compute_age_in_days
            )
            df['days_since_update'] = df['days_since_update'].fillna(0)
            report["features_added"].append('days_since_update')
            
            report["with_updated_dates"] = df[updated_date_col].notna().sum()
        
        # Add market momentum placeholder (would need historical data)
        df['market_momentum'] = 0.6  # Default mid-range value
        report["features_added"].append('market_momentum')
        
        logger.info(f"✓ TEMPORAL FEATURES COMPUTED")
        logger.info(f"  - Features: {len(report['features_added'])}")
        
        return df, report


def run_temporal_features_pipeline(
    df: pd.DataFrame,
    created_date_col: Optional[str] = None,
    updated_date_col: Optional[str] = None
) -> Tuple[pd.DataFrame, Dict]:
    """Execute temporal features pipeline"""
    processor = TemporalFeatureProcessor()
    processed_df, report = processor.compute_temporal_features(
        df, created_date_col, updated_date_col
    )
    
    logger.info("=" * 60)
    logger.info("TEMPORAL FEATURES PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "created_date": [
            "2023-01-15",
            "2023-05-20",
            "2023-09-10"
        ]
    })
    
    processed_df, report = run_temporal_features_pipeline(example_df, "created_date")
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
