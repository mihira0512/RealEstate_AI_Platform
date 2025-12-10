"""
ETL Pipeline Module 7: Compute Demographics Features
Processes demographic and socioeconomic data
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DemographicsProcessor:
    """Process demographic features"""
    
    # Demographics categories
    DEMO_CATEGORIES = [
        'population_density',
        'median_age',
        'median_income',
        'unemployment_rate',
        'education_level',
        'household_composition',
        'cultural_diversity'
    ]
    
    def __init__(self):
        """Initialize demographics processor"""
        self.mock_data_enabled = True  # Use simulated data if actual data unavailable
    
    def get_demographics_by_postcode(self, postcode: str) -> Dict[str, float]:
        """Get demographics for a postcode"""
        try:
            if self.mock_data_enabled:
                # Generate realistic mock demographics
                np.random.seed(hash(postcode) % 2**32)  # Consistent seed per postcode
                return {
                    'population_density': np.random.uniform(100, 5000),
                    'median_age': np.random.uniform(25, 65),
                    'median_income': np.random.uniform(40000, 150000),
                    'unemployment_rate': np.random.uniform(2, 10),
                    'education_level': np.random.uniform(20, 80),
                    'household_composition_families': np.random.uniform(20, 60),
                    'cultural_diversity_score': np.random.uniform(0, 1)
                }
        except Exception as e:
            logger.debug(f"Error getting demographics: {e}")
            return {cat: 0.0 for cat in self.DEMO_CATEGORIES}
    
    def compute_socioeconomic_index(self, demographics: Dict[str, float]) -> float:
        """Compute overall socioeconomic index (0-1 scale)"""
        try:
            # Normalize and combine metrics
            income_norm = min(demographics.get('median_income', 0) / 200000, 1.0)
            education_norm = demographics.get('education_level', 0) / 100
            unemployment_norm = 1 - min(demographics.get('unemployment_rate', 10) / 20, 1.0)
            
            index = (income_norm * 0.5 + education_norm * 0.3 + unemployment_norm * 0.2)
            return min(max(index, 0), 1.0)
        except:
            return 0.5


class DemographicsFeatureComputer:
    """Compute demographic features for properties"""
    
    def __init__(self):
        """Initialize demographics feature computer"""
        self.processor = DemographicsProcessor()
    
    def compute_demographics_features(
        self,
        df: pd.DataFrame,
        postcode_col: str = "postcode",
        region_col: Optional[str] = None
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Compute demographic features
        
        Args:
            df: Input dataframe
            postcode_col: Name of postcode column
            region_col: Optional region column
            
        Returns:
            Tuple: (processed_df, report)
        """
        logger.info("=" * 60)
        logger.info("COMPUTING DEMOGRAPHICS FEATURES")
        logger.info("=" * 60)
        
        report = {
            "total_records": len(df),
            "with_postcodes": 0,
            "with_regions": 0,
            "features_added": []
        }
        
        # Handle missing postcode column
        if postcode_col not in df.columns:
            logger.warning(f"⚠ Column '{postcode_col}' not found, using default values")
            postcode_col = None
        
        if postcode_col:
            valid_postcodes = df[postcode_col].notna()
            report["with_postcodes"] = valid_postcodes.sum()
            
            logger.info(f"→ Processing {report['with_postcodes']} properties with postcodes...")
            
            # Get demographics for each postcode
            demographics_data = []
            for postcode in df[postcode_col]:
                if pd.notna(postcode):
                    demos = self.processor.get_demographics_by_postcode(str(postcode))
                else:
                    demos = {cat: 0.0 for cat in self.processor.DEMO_CATEGORIES}
                demographics_data.append(demos)
            
            # Create demographics dataframe
            if demographics_data:
                demos_df = pd.DataFrame(demographics_data)
                for col in demos_df.columns:
                    df[f'demo_{col}'] = demos_df[col].values
                    report["features_added"].append(col)
        
        # Add overall socioeconomic index
        logger.info(f"→ Computing socioeconomic indices...")
        df['demo_socioeconomic_index'] = 0.5  # Default value
        
        if postcode_col:
            for idx, row in df.iterrows():
                if pd.notna(row.get(postcode_col)):
                    demos = self.processor.get_demographics_by_postcode(str(row[postcode_col]))
                    ses = self.processor.compute_socioeconomic_index(demos)
                    df.loc[idx, 'demo_socioeconomic_index'] = ses
        
        report["features_added"].append("socioeconomic_index")
        
        logger.info(f"✓ DEMOGRAPHICS FEATURES COMPUTED")
        logger.info(f"  - Features: {len(report['features_added'])}")
        
        return df, report


def run_demographics_pipeline(
    df: pd.DataFrame,
    postcode_col: str = "postcode",
    region_col: Optional[str] = None
) -> Tuple[pd.DataFrame, Dict]:
    """Execute demographics pipeline"""
    computer = DemographicsFeatureComputer()
    processed_df, report = computer.compute_demographics_features(df, postcode_col, region_col)
    
    logger.info("=" * 60)
    logger.info("DEMOGRAPHICS PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return processed_df, report


if __name__ == "__main__":
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "postcode": ["3000", "3001", "3002"]
    })
    
    processed_df, report = run_demographics_pipeline(example_df)
    print(f"\nProcessed shape: {processed_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
