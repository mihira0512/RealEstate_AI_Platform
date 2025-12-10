"""
ETL Pipeline Module 9: Merge Multimodal Features
Combines all feature modalities into final dataset
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Optional, Tuple, List
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class FeatureMerger:
    """Merge multiple feature modalities"""
    
    # Feature groups by modality
    FEATURE_MODALITIES = {
        'tabular': ['price', 'bedrooms', 'bathrooms', 'land_size', 'property_type'],
        'text': ['text_embedding', 'description_word_count', 'description_has_description'],
        'image': ['image_embedding', 'image_has_image', 'image_width', 'image_height'],
        'geo': ['latitude', 'longitude', 'h3_index', 'h3_parent', 'distance_to_cbd'],
        'poi': ['poi_cafes', 'poi_restaurants', 'poi_schools', 'poi_hospitals', 'poi_parks'],
        'demographics': ['demo_population_density', 'demo_median_income', 'demo_socioeconomic_index'],
        'temporal': ['created_month', 'created_year', 'listing_age_days', 'market_momentum']
    }
    
    def __init__(self):
        """Initialize feature merger"""
        self.merge_report = {}
    
    def validate_embeddings(self, embedding_col: str, expected_dim: int) -> int:
        """Validate embedding dimensions"""
        valid_count = 0
        try:
            for val in embedding_col:
                if isinstance(val, list) and len(val) == expected_dim:
                    valid_count += 1
        except:
            pass
        return valid_count
    
    def check_missing_modalities(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Check which features are missing by modality"""
        missing = {}
        
        for modality, features in self.FEATURE_MODALITIES.items():
            missing_features = [f for f in features if f not in df.columns]
            if missing_features:
                missing[modality] = missing_features
        
        return missing
    
    def create_missing_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create missing columns with default values"""
        for modality, features in self.FEATURE_MODALITIES.items():
            for feature in features:
                if feature not in df.columns:
                    if 'embedding' in feature:
                        # Create zero embedding
                        embedding_dim = 768 if 'text' in feature else 1024
                        df[feature] = [np.zeros(embedding_dim).tolist() for _ in range(len(df))]
                    elif 'price' in feature.lower():
                        df[feature] = 0.0
                    else:
                        df[feature] = 0
        
        return df
    
    def normalize_features(self, df: pd.DataFrame, exclude_patterns: List[str] = None) -> pd.DataFrame:
        """Normalize numeric features to 0-1 range"""
        if exclude_patterns is None:
            exclude_patterns = ['embedding', 'id', 'address', 'property_type', 'postcode']
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            # Skip if matches exclude pattern
            if any(pattern in col for pattern in exclude_patterns):
                continue
            
            # Skip if all zeros
            if df[col].sum() == 0:
                continue
            
            try:
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val > min_val:
                    df[col] = (df[col] - min_val) / (max_val - min_val)
            except:
                pass
        
        return df
    
    def merge_features(
        self,
        df: pd.DataFrame,
        normalize: bool = True,
        drop_redundant: bool = True
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Merge all features and prepare final dataset
        
        Args:
            df: Input dataframe with all features
            normalize: Whether to normalize numeric features
            drop_redundant: Whether to drop redundant columns
            
        Returns:
            Tuple: (merged_df, report)
        """
        logger.info("=" * 60)
        logger.info("MERGING MULTIMODAL FEATURES")
        logger.info("=" * 60)
        
        report = {
            "input_shape": df.shape,
            "missing_modalities": {},
            "created_columns": 0,
            "normalized_features": 0,
            "final_shape": None,
            "modalities_present": {}
        }
        
        # Check missing modalities
        logger.info("→ Checking feature coverage...")
        missing = self.check_missing_modalities(df)
        report["missing_modalities"] = missing
        
        if missing:
            logger.warning(f"⚠ Missing features in {len(missing)} modalities:")
            for modality, features in missing.items():
                logger.warning(f"  - {modality}: {features}")
            
            # Create missing columns
            logger.info("→ Creating missing columns with default values...")
            df = self.create_missing_columns(df)
            report["created_columns"] = sum(len(v) for v in missing.values())
        
        # Validate embeddings
        logger.info("→ Validating embeddings...")
        if 'text_embedding' in df.columns:
            valid = self.validate_embeddings(df['text_embedding'], 768)
            report["text_embedding_valid"] = valid
        
        if 'image_embedding' in df.columns:
            valid = self.validate_embeddings(df['image_embedding'], 1024)
            report["image_embedding_valid"] = valid
        
        # Normalize features
        if normalize:
            logger.info("→ Normalizing numeric features...")
            df = self.normalize_features(df)
            report["normalized_features"] = len(df.select_dtypes(include=[np.number]).columns)
        
        # Drop redundant columns
        if drop_redundant:
            logger.info("→ Dropping redundant columns...")
            redundant_patterns = ['_clean', '_raw', 'description_', 'image_metadata']
            cols_before = len(df.columns)
            
            for col in df.columns.copy():
                if any(pattern in col for pattern in redundant_patterns):
                    try:
                        df.drop(col, axis=1, inplace=True)
                    except:
                        pass
            
            logger.info(f"  Dropped {cols_before - len(df.columns)} redundant columns")
        
        # Count modalities present
        logger.info("→ Computing modality coverage...")
        for modality, features in self.FEATURE_MODALITIES.items():
            present = [f for f in features if f in df.columns]
            if present:
                report["modalities_present"][modality] = len(present)
        
        report["final_shape"] = df.shape
        
        logger.info(f"✓ FEATURES MERGED")
        logger.info(f"  - Input shape: {report['input_shape']}")
        logger.info(f"  - Output shape: {report['final_shape']}")
        logger.info(f"  - Modalities: {len(report['modalities_present'])}")
        
        return df, report


def run_merge_pipeline(
    df: pd.DataFrame,
    normalize: bool = True,
    drop_redundant: bool = True
) -> Tuple[pd.DataFrame, Dict]:
    """Execute merge pipeline"""
    merger = FeatureMerger()
    merged_df, report = merger.merge_features(df, normalize, drop_redundant)
    
    logger.info("=" * 60)
    logger.info("MERGE PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return merged_df, report


if __name__ == "__main__":
    # Example usage
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "price": [500000, 600000, 550000],
        "bedrooms": [3, 4, 3],
        "bathrooms": [2, 2.5, 2],
        "latitude": [-37.8136, -37.7953, -37.8020],
        "longitude": [144.9631, 144.9778, 144.9534]
    })
    
    merged_df, report = run_merge_pipeline(example_df)
    print(f"\nMerged shape: {merged_df.shape}")
    print(f"\nReport:\n{json.dumps(report, indent=2, default=str)}")
