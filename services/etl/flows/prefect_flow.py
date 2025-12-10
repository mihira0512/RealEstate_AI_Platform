"""
Prefect 3.0 Orchestration Flow
Coordinates all ETL pipeline tasks in proper sequence
"""

import logging
from typing import Dict, Optional, Tuple
import pandas as pd
from pathlib import Path
import json

try:
    from prefect import flow, task
    PREFECT_AVAILABLE = True
except ImportError:
    PREFECT_AVAILABLE = False
    # Create mock decorators
    def flow(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator
    
    def task(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator

# Import all pipeline modules
from pipelines.download_kaggle_datasets import run_download_pipeline
from pipelines.ingest_property_data import run_ingest_pipeline
from pipelines.process_text_descriptions import run_text_processing_pipeline
from pipelines.process_images import run_image_processing_pipeline
from pipelines.compute_geo_features import run_geo_features_pipeline
from pipelines.compute_poi_features import run_poi_features_pipeline
from pipelines.compute_demographics import run_demographics_pipeline
from pipelines.compute_temporal_features import run_temporal_features_pipeline
from pipelines.merge_features import run_merge_pipeline
from pipelines.save_final_dataset import run_save_pipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Define Prefect tasks (if available) or mock them if not
if PREFECT_AVAILABLE:
    @task(name="Download Data", retries=2, retry_delay_seconds=10)
    def task_download(output_dir: str = "../../data/raw") -> Dict:
        """Task: Download datasets from Kaggle"""
        logger.info("→ Starting download task...")
        result = run_download_pipeline(output_dir=output_dir)
        return result
    
    @task(name="Ingest Data", retries=2, retry_delay_seconds=10)
    def task_ingest(raw_data_dir: str = "../../data/raw") -> Tuple[Optional[pd.DataFrame], Dict]:
        """Task: Ingest raw data"""
        logger.info("→ Starting ingest task...")
        df, report = run_ingest_pipeline(raw_data_dir)
        return df, report
    
    @task(name="Process Text", retries=1)
    def task_process_text(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Process text descriptions"""
        logger.info("→ Starting text processing task...")
        processed_df, report = run_text_processing_pipeline(df)
        return processed_df, report
    
    @task(name="Process Images", retries=1)
    def task_process_images(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Process images"""
        logger.info("→ Starting image processing task...")
        processed_df, report = run_image_processing_pipeline(df)
        return processed_df, report
    
    @task(name="Compute Geo Features")
    def task_compute_geo(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Compute geographic features"""
        logger.info("→ Starting geo features task...")
        processed_df, report = run_geo_features_pipeline(df)
        return processed_df, report
    
    @task(name="Compute POI Features")
    def task_compute_poi(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Compute POI features"""
        logger.info("→ Starting POI features task...")
        processed_df, report = run_poi_features_pipeline(df)
        return processed_df, report
    
    @task(name="Compute Demographics")
    def task_compute_demographics(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Compute demographics"""
        logger.info("→ Starting demographics task...")
        processed_df, report = run_demographics_pipeline(df)
        return processed_df, report
    
    @task(name="Compute Temporal Features")
    def task_compute_temporal(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Compute temporal features"""
        logger.info("→ Starting temporal features task...")
        processed_df, report = run_temporal_features_pipeline(df, "created_date", "updated_date")
        return processed_df, report
    
    @task(name="Merge Features")
    def task_merge(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Task: Merge all features"""
        logger.info("→ Starting merge task...")
        merged_df, report = run_merge_pipeline(df)
        return merged_df, report
    
    @task(name="Save Dataset")
    def task_save(df: pd.DataFrame, output_dir: str = "../../data/final") -> Tuple[pd.DataFrame, Dict]:
        """Task: Save final dataset"""
        logger.info("→ Starting save task...")
        saved_df, report = run_save_pipeline(df, output_dir=output_dir)
        return saved_df, report
    
    @flow(name="MHPP ETL Pipeline")
    def etl_pipeline(
        download_data: bool = False,
        use_gpu: bool = True,
        raw_data_dir: str = "../../data/raw",
        final_data_dir: str = "../../data/final"
    ) -> Dict:
        """
        Main ETL orchestration flow
        
        Args:
            download_data: Whether to download from Kaggle
            use_gpu: Whether to use GPU for embeddings
            raw_data_dir: Directory with raw data
            final_data_dir: Directory for final data
            
        Returns:
            Dict: Pipeline execution report
        """
        logger.info("=" * 70)
        logger.info("STARTING MHPP ETL PIPELINE")
        logger.info("=" * 70)
        
        execution_report = {
            "pipeline_name": "MHPP ETL Pipeline",
            "status": "running",
            "tasks_executed": [],
            "tasks_failed": [],
            "final_dataset_shape": None
        }
        
        try:
            # Step 1: Download (optional)
            if download_data:
                logger.info("\n[Step 1/9] Downloading data...")
                download_result = task_download(raw_data_dir)
                execution_report["tasks_executed"].append(("download", True))
            else:
                logger.info("\n[Step 1/9] Skipping download (using existing data)")
                execution_report["tasks_executed"].append(("download", False))
            
            # Step 2: Ingest
            logger.info("\n[Step 2/9] Ingesting data...")
            df, ingest_report = task_ingest(raw_data_dir)
            
            if df is None or len(df) == 0:
                raise ValueError("Ingest failed: no data loaded")
            
            logger.info(f"  Loaded {len(df)} records with {len(df.columns)} columns")
            execution_report["tasks_executed"].append(("ingest", True))
            
            # Step 3: Process Text
            logger.info("\n[Step 3/9] Processing text descriptions...")
            df, text_report = task_process_text(df)
            execution_report["tasks_executed"].append(("process_text", True))
            
            # Step 4: Process Images
            logger.info("\n[Step 4/9] Processing images...")
            df, image_report = task_process_images(df)
            execution_report["tasks_executed"].append(("process_images", True))
            
            # Step 5: Compute Geo Features
            logger.info("\n[Step 5/9] Computing geographic features...")
            df, geo_report = task_compute_geo(df)
            execution_report["tasks_executed"].append(("compute_geo", True))
            
            # Step 6: Compute POI Features
            logger.info("\n[Step 6/9] Computing POI features...")
            df, poi_report = task_compute_poi(df)
            execution_report["tasks_executed"].append(("compute_poi", True))
            
            # Step 7: Compute Demographics
            logger.info("\n[Step 7/9] Computing demographics...")
            df, demo_report = task_compute_demographics(df)
            execution_report["tasks_executed"].append(("compute_demographics", True))
            
            # Step 8: Compute Temporal Features
            logger.info("\n[Step 8/9] Computing temporal features...")
            df, temporal_report = task_compute_temporal(df)
            execution_report["tasks_executed"].append(("compute_temporal", True))
            
            # Step 9: Merge All Features
            logger.info("\n[Step 9/9] Merging features...")
            df, merge_report = task_merge(df)
            execution_report["tasks_executed"].append(("merge", True))
            
            # Final: Save Dataset
            logger.info("\n[Final] Saving dataset...")
            df, save_report = task_save(df, final_data_dir)
            execution_report["tasks_executed"].append(("save", True))
            
            execution_report["final_dataset_shape"] = df.shape if df is not None else None
            execution_report["status"] = "completed"
            
            logger.info("\n" + "=" * 70)
            logger.info("✓ ETL PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 70)
            logger.info(f"Final dataset shape: {df.shape}")
            logger.info(f"Columns: {len(df.columns)}")
            
        except Exception as e:
            logger.error(f"\n✗ ETL PIPELINE FAILED: {e}")
            execution_report["status"] = "failed"
            execution_report["error"] = str(e)
            raise
        
        return execution_report

else:
    # Fallback: define functions without Prefect decorator
    def etl_pipeline(
        download_data: bool = False,
        use_gpu: bool = True,
        raw_data_dir: str = "../../data/raw",
        final_data_dir: str = "../../data/final"
    ) -> Dict:
        """
        Main ETL orchestration (without Prefect)
        """
        logger.info("=" * 70)
        logger.info("STARTING MHPP ETL PIPELINE (no Prefect orchestration)")
        logger.info("=" * 70)
        
        execution_report = {
            "pipeline_name": "MHPP ETL Pipeline",
            "status": "running",
            "tasks_executed": [],
            "tasks_failed": [],
            "final_dataset_shape": None
        }
        
        try:
            # Step 1: Download (optional)
            if download_data:
                logger.info("\n[Step 1/10] Downloading data...")
                download_result = run_download_pipeline(raw_data_dir)
                execution_report["tasks_executed"].append(("download", True))
            
            # Step 2: Ingest
            logger.info("\n[Step 2/10] Ingesting data...")
            df, ingest_report = run_ingest_pipeline(raw_data_dir)
            
            if df is None or len(df) == 0:
                raise ValueError("Ingest failed: no data loaded")
            
            logger.info(f"  Loaded {len(df)} records")
            execution_report["tasks_executed"].append(("ingest", True))
            
            # Step 3: Process Text
            logger.info("\n[Step 3/10] Processing text...")
            df, text_report = run_text_processing_pipeline(df)
            execution_report["tasks_executed"].append(("text", True))
            
            # Step 4: Process Images
            logger.info("\n[Step 4/10] Processing images...")
            df, image_report = run_image_processing_pipeline(df)
            execution_report["tasks_executed"].append(("images", True))
            
            # Step 5: Geo Features
            logger.info("\n[Step 5/10] Computing geo features...")
            df, geo_report = run_geo_features_pipeline(df)
            execution_report["tasks_executed"].append(("geo", True))
            
            # Step 6: POI Features
            logger.info("\n[Step 6/10] Computing POI features...")
            df, poi_report = run_poi_features_pipeline(df)
            execution_report["tasks_executed"].append(("poi", True))
            
            # Step 7: Demographics
            logger.info("\n[Step 7/10] Computing demographics...")
            df, demo_report = run_demographics_pipeline(df)
            execution_report["tasks_executed"].append(("demographics", True))
            
            # Step 8: Temporal
            logger.info("\n[Step 8/10] Computing temporal features...")
            df, temporal_report = run_temporal_features_pipeline(df)
            execution_report["tasks_executed"].append(("temporal", True))
            
            # Step 9: Merge
            logger.info("\n[Step 9/10] Merging features...")
            df, merge_report = run_merge_pipeline(df)
            execution_report["tasks_executed"].append(("merge", True))
            
            # Step 10: Save
            logger.info("\n[Step 10/10] Saving dataset...")
            df, save_report = run_save_pipeline(df, final_data_dir)
            execution_report["tasks_executed"].append(("save", True))
            
            execution_report["final_dataset_shape"] = df.shape
            execution_report["status"] = "completed"
            
            logger.info("\n" + "=" * 70)
            logger.info("✓ ETL PIPELINE COMPLETED")
            logger.info("=" * 70)
            
        except Exception as e:
            logger.error(f"\n✗ ETL PIPELINE FAILED: {e}")
            execution_report["status"] = "failed"
            execution_report["error"] = str(e)
            raise
        
        return execution_report


if __name__ == "__main__":
    # Run the pipeline
    report = etl_pipeline(
        download_data=False,  # Skip download, use existing data
        use_gpu=True,
        raw_data_dir="../../data/raw",
        final_data_dir="../../data/final"
    )
    
    print("\n" + "=" * 70)
    print("PIPELINE EXECUTION REPORT")
    print("=" * 70)
    print(json.dumps(report, indent=2, default=str))
