"""
ETL Pipeline Module 2: Ingest Property Data
Loads raw CSV/JSON files into pandas dataframes with validation
"""

import pandas as pd
import json
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple, List
from datetime import datetime
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PropertyDataIngestor:
    """Ingest and validate raw property data"""
    
    # Expected columns for property data
    REQUIRED_COLUMNS = {
        'id', 'address', 'price', 'bedrooms', 'bathrooms', 'land_size',
        'property_type', 'latitude', 'longitude'
    }
    
    # Optional columns that might exist
    OPTIONAL_COLUMNS = {
        'description', 'year_built', 'council_area', 'postcode', 
        'region_name', 'created_date', 'updated_date', 'image_count'
    }
    
    def __init__(self, raw_data_dir: str = "data/raw"):
        """
        Initialize data ingestor
        
        Args:
            raw_data_dir: Directory containing raw data files
        """
        self.raw_data_dir = Path(raw_data_dir)
        self.ingestible_files = []
        self.validation_report = {}
        
    def discover_data_files(self) -> Dict[str, List[Path]]:
        """
        Discover all CSV and JSON files in raw data directory
        
        Returns:
            Dict: Files grouped by format {'csv': [...], 'json': [...]}
        """
        files_by_format = {'csv': [], 'json': []}
        
        try:
            # Search recursively for CSV files
            csv_files = list(self.raw_data_dir.rglob('*.csv'))
            files_by_format['csv'] = csv_files
            
            # Search recursively for JSON files
            json_files = list(self.raw_data_dir.rglob('*.json'))
            files_by_format['json'] = json_files
            
            total = len(csv_files) + len(json_files)
            logger.info(f"✓ Discovered {len(csv_files)} CSV files, {len(json_files)} JSON files")
            
            for csv_file in csv_files:
                logger.debug(f"  - {csv_file.relative_to(self.raw_data_dir)}")
            
            return files_by_format
            
        except Exception as e:
            logger.error(f"✗ Error discovering data files: {e}")
            return files_by_format
    
    def load_csv(self, file_path: Path) -> Optional[pd.DataFrame]:
        """
        Load a CSV file with error handling
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            DataFrame or None if failed
        """
        try:
            logger.info(f"→ Loading CSV: {file_path.name}")
            
            # Try common encodings
            for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                try:
                    df = pd.read_csv(
                        file_path,
                        encoding=encoding,
                        low_memory=False,
                        parse_dates=['created_date', 'updated_date', 'date'] if any(
                            col in str(file_path).lower() for col in ['date', 'time']
                        ) else None
                    )
                    logger.info(f"✓ Loaded {len(df)} rows with {len(df.columns)} columns")
                    return df
                except UnicodeDecodeError:
                    continue
            
            logger.error(f"✗ Could not decode file {file_path.name} with any encoding")
            return None
            
        except pd.errors.ParserError as e:
            logger.error(f"✗ Parse error in {file_path.name}: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ Error loading {file_path.name}: {e}")
            return None
    
    def load_json(self, file_path: Path) -> Optional[pd.DataFrame]:
        """
        Load a JSON file with error handling
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            DataFrame or None if failed
        """
        try:
            logger.info(f"→ Loading JSON: {file_path.name}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle different JSON structures
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                # Try to find data array in dict
                for key in ['data', 'records', 'properties', 'items']:
                    if key in data and isinstance(data[key], list):
                        df = pd.DataFrame(data[key])
                        break
                else:
                    df = pd.DataFrame([data])
            else:
                logger.error(f"✗ Unsupported JSON structure in {file_path.name}")
                return None
            
            logger.info(f"✓ Loaded {len(df)} rows with {len(df.columns)} columns")
            return df
            
        except json.JSONDecodeError as e:
            logger.error(f"✗ JSON decode error in {file_path.name}: {e}")
            return None
        except Exception as e:
            logger.error(f"✗ Error loading {file_path.name}: {e}")
            return None
    
    def validate_property_data(self, df: pd.DataFrame, file_name: str = "unknown") -> Tuple[bool, Dict]:
        """
        Validate property dataframe against schema
        
        Args:
            df: DataFrame to validate
            file_name: Name of source file
            
        Returns:
            Tuple: (is_valid, validation_report)
        """
        report = {
            "file": file_name,
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "issues": [],
            "warnings": [],
            "data_types": df.dtypes.to_dict()
        }
        
        # Check for required columns (case-insensitive)
        df.columns = df.columns.str.lower().str.strip()
        missing_cols = self.REQUIRED_COLUMNS - set(df.columns)
        
        if missing_cols:
            report["issues"].append(f"Missing required columns: {missing_cols}")
        
        # Check for duplicates
        if df.duplicated().any():
            dup_count = df.duplicated().sum()
            report["warnings"].append(f"Found {dup_count} duplicate rows")
        
        # Check for null values in key columns
        for col in self.REQUIRED_COLUMNS & set(df.columns):
            null_count = df[col].isnull().sum()
            if null_count > 0:
                pct = (null_count / len(df)) * 100
                if pct > 50:
                    report["issues"].append(f"Column '{col}' has {pct:.1f}% null values")
                elif pct > 10:
                    report["warnings"].append(f"Column '{col}' has {pct:.1f}% null values")
        
        # Validate numeric columns
        for col in ['price', 'bedrooms', 'bathrooms', 'land_size']:
            if col in df.columns:
                try:
                    pd.to_numeric(df[col], errors='coerce')
                    invalid = df[col].apply(lambda x: not isinstance(x, (int, float, np.number))).sum()
                    if invalid > 0:
                        report["warnings"].append(f"Column '{col}' has {invalid} non-numeric values")
                except:
                    pass
        
        # Validate coordinates
        if 'latitude' in df.columns and 'longitude' in df.columns:
            invalid_coords = (
                (df['latitude'] < -90) | (df['latitude'] > 90) |
                (df['longitude'] < -180) | (df['longitude'] > 180)
            ).sum()
            if invalid_coords > 0:
                report["issues"].append(f"Found {invalid_coords} invalid coordinate pairs")
        
        is_valid = len(report["issues"]) == 0
        report["is_valid"] = is_valid
        
        return is_valid, report
    
    def ingest_all_files(self) -> Tuple[Optional[pd.DataFrame], Dict]:
        """
        Discover and ingest all data files
        
        Returns:
            Tuple: (combined_dataframe, ingestion_report)
        """
        logger.info("=" * 60)
        logger.info("STARTING DATA INGESTION")
        logger.info("=" * 60)
        
        # Discover files
        files_by_format = self.discover_data_files()
        report = {
            "total_files": len(files_by_format['csv']) + len(files_by_format['json']),
            "successful_loads": 0,
            "failed_loads": 0,
            "file_reports": [],
            "combined_shape": None
        }
        
        dataframes = []
        
        # Load CSV files
        for csv_file in files_by_format['csv']:
            df = self.load_csv(csv_file)
            if df is not None:
                is_valid, validation_report = self.validate_property_data(df, csv_file.name)
                report["file_reports"].append(validation_report)
                
                if is_valid or len(validation_report["issues"]) == 0:
                    dataframes.append(df)
                    report["successful_loads"] += 1
                    logger.info(f"✓ Validated and ingested: {csv_file.name}")
                else:
                    report["failed_loads"] += 1
                    logger.warning(f"⚠ Validation issues in {csv_file.name}: {validation_report['issues']}")
            else:
                report["failed_loads"] += 1
        
        # Load JSON files
        for json_file in files_by_format['json']:
            df = self.load_json(json_file)
            if df is not None:
                is_valid, validation_report = self.validate_property_data(df, json_file.name)
                report["file_reports"].append(validation_report)
                
                if is_valid or len(validation_report["issues"]) == 0:
                    dataframes.append(df)
                    report["successful_loads"] += 1
                    logger.info(f"✓ Validated and ingested: {json_file.name}")
                else:
                    report["failed_loads"] += 1
                    logger.warning(f"⚠ Validation issues in {json_file.name}: {validation_report['issues']}")
            else:
                report["failed_loads"] += 1
        
        # Combine all dataframes
        if dataframes:
            combined_df = pd.concat(dataframes, ignore_index=True, sort=False)
            report["combined_shape"] = (len(combined_df), len(combined_df.columns))
            logger.info(f"✓ Combined {len(dataframes)} files into {len(combined_df)} total rows")
            return combined_df, report
        else:
            logger.error("✗ No valid dataframes to combine")
            return None, report


def run_ingest_pipeline(raw_data_dir: str = "data/raw") -> Tuple[Optional[pd.DataFrame], Dict]:
    """
    Execute the ingest pipeline
    
    Args:
        raw_data_dir: Directory containing raw data files
        
    Returns:
        Tuple: (combined_dataframe, report)
    """
    ingestor = PropertyDataIngestor(raw_data_dir)
    combined_df, report = ingestor.ingest_all_files()
    
    logger.info("=" * 60)
    logger.info(f"INGEST PIPELINE COMPLETED: {report['successful_loads']} files loaded")
    logger.info("=" * 60)
    
    return combined_df, report


if __name__ == "__main__":
    combined_df, report = run_ingest_pipeline()
    if combined_df is not None:
        print(f"\nIngested data shape: {combined_df.shape}")
        print(f"Columns: {list(combined_df.columns)}")
        print(f"\nFirst few rows:\n{combined_df.head()}")
