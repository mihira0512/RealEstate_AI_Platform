"""
ETL Pipeline Module 10: Save Final Dataset
Saves processed data to multiple formats and databases
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple, List
import json
import pickle
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DatasetSaver:
    """Save processed datasets to various formats"""
    
    # Supported formats
    FORMATS = ['csv', 'parquet', 'pickle', 'json']
    
    def __init__(self, output_dir: str = "data/final"):
        """
        Initialize dataset saver
        
        Args:
            output_dir: Directory to save files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_csv(self, df: pd.DataFrame, filename: str) -> bool:
        """Save dataframe as CSV"""
        try:
            file_path = self.output_dir / f"{filename}.csv"
            
            # Don't save embedding columns as text (too large)
            save_df = df.copy()
            embedding_cols = [col for col in save_df.columns if 'embedding' in col]
            save_df = save_df.drop(embedding_cols, axis=1)
            
            save_df.to_csv(file_path, index=False)
            logger.info(f"✓ Saved CSV: {file_path.name} ({len(save_df)} rows)")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to save CSV: {e}")
            return False
    
    def save_parquet(self, df: pd.DataFrame, filename: str) -> bool:
        """Save dataframe as Parquet (efficient for large datasets)"""
        try:
            file_path = self.output_dir / f"{filename}.parquet"
            df.to_parquet(file_path, compression='snappy', index=False)
            logger.info(f"✓ Saved Parquet: {file_path.name} ({len(df)} rows)")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to save Parquet: {e}")
            return False
    
    def save_pickle(self, df: pd.DataFrame, filename: str) -> bool:
        """Save dataframe as pickle (preserves all dtypes)"""
        try:
            file_path = self.output_dir / f"{filename}.pkl"
            df.to_pickle(file_path)
            logger.info(f"✓ Saved Pickle: {file_path.name} ({len(df)} rows)")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to save Pickle: {e}")
            return False
    
    def save_json(self, df: pd.DataFrame, filename: str, sample_size: int = 100) -> bool:
        """Save sample as JSON"""
        try:
            file_path = self.output_dir / f"{filename}_sample.json"
            
            # Save sample
            sample_df = df.head(sample_size)
            
            # Convert to dict with special handling for lists/arrays
            records = []
            for _, row in sample_df.iterrows():
                record = {}
                for col, val in row.items():
                    if isinstance(val, (list, np.ndarray)):
                        # For embeddings, save first 10 values only
                        if isinstance(val, np.ndarray):
                            val = val.tolist()
                        if len(val) > 10:
                            record[col] = f"[{val[0]:.4f}, ..., {val[-1]:.4f}] ({len(val)}D)"
                        else:
                            record[col] = val
                    elif isinstance(val, np.number):
                        record[col] = float(val)
                    else:
                        record[col] = val
                records.append(record)
            
            with open(file_path, 'w') as f:
                json.dump(records, f, indent=2, default=str)
            
            logger.info(f"✓ Saved JSON sample: {file_path.name} ({len(records)} records)")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to save JSON: {e}")
            return False
    
    def save_statistics(self, df: pd.DataFrame, filename: str) -> bool:
        """Save dataset statistics"""
        try:
            file_path = self.output_dir / f"{filename}_statistics.json"
            
            stats = {
                "timestamp": datetime.now().isoformat(),
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "columns": list(df.columns),
                "dtypes": df.dtypes.astype(str).to_dict(),
                "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2,
                "null_counts": df.isnull().sum().to_dict(),
                "numeric_stats": df.describe().to_dict(orient='index')
            }
            
            with open(file_path, 'w') as f:
                json.dump(stats, f, indent=2, default=str)
            
            logger.info(f"✓ Saved statistics: {file_path.name}")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to save statistics: {e}")
            return False
    
    def save_dataset(
        self,
        df: pd.DataFrame,
        base_filename: str,
        formats: List[str] = None,
        save_stats: bool = True
    ) -> Tuple[bool, Dict]:
        """
        Save dataset in multiple formats
        
        Args:
            df: Dataframe to save
            base_filename: Base filename (without extension)
            formats: List of formats to save ('csv', 'parquet', 'pickle', 'json')
            save_stats: Whether to save statistics
            
        Returns:
            Tuple: (success, report)
        """
        if formats is None:
            formats = ['parquet', 'csv']  # Default: efficient + readable
        
        report = {
            "filename": base_filename,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "saved_formats": {},
            "statistics_saved": False
        }
        
        # Save in requested formats
        for fmt in formats:
            if fmt not in self.FORMATS:
                logger.warning(f"⚠ Unknown format: {fmt}")
                continue
            
            if fmt == 'csv':
                success = self.save_csv(df, base_filename)
            elif fmt == 'parquet':
                success = self.save_parquet(df, base_filename)
            elif fmt == 'pickle':
                success = self.save_pickle(df, base_filename)
            elif fmt == 'json':
                success = self.save_json(df, base_filename)
            else:
                success = False
            
            report["saved_formats"][fmt] = success
        
        # Save statistics
        if save_stats:
            report["statistics_saved"] = self.save_statistics(df, base_filename)
        
        return True, report


def run_save_pipeline(
    df: pd.DataFrame,
    base_filename: str = "mhpp_dataset",
    output_dir: str = "data/final",
    formats: List[str] = None,
    save_stats: bool = True
) -> Tuple[pd.DataFrame, Dict]:
    """
    Execute save pipeline
    
    Args:
        df: Dataframe to save
        base_filename: Base filename
        output_dir: Output directory
        formats: Formats to save
        save_stats: Whether to save statistics
        
    Returns:
        Tuple: (df, report)
    """
    logger.info("=" * 60)
    logger.info("SAVING FINAL DATASET")
    logger.info("=" * 60)
    
    saver = DatasetSaver(output_dir)
    success, report = saver.save_dataset(df, base_filename, formats, save_stats)
    
    if success:
        logger.info(f"✓ DATASET SAVED")
        logger.info(f"  - Location: {saver.output_dir}")
        logger.info(f"  - Formats: {', '.join([k for k, v in report['saved_formats'].items() if v])}")
    
    logger.info("=" * 60)
    logger.info("SAVE PIPELINE COMPLETE")
    logger.info("=" * 60)
    
    return df, report


if __name__ == "__main__":
    # Example usage
    example_df = pd.DataFrame({
        "id": [1, 2, 3],
        "price": [500000, 600000, 550000],
        "bedrooms": [3, 4, 3],
        "description": ["Nice house", "Great property", "Lovely home"]
    })
    
    df, report = run_save_pipeline(example_df, "example_dataset")
    print(f"\nDataset saved!")
    print(f"Report:\n{json.dumps(report, indent=2, default=str)}")
