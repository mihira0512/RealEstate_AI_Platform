"""
ETL Pipeline Module 1: Download Kaggle Datasets
Handles downloading property datasets from Kaggle API
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
import subprocess
import zipfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KaggleDatasetDownloader:
    """Download and manage Kaggle property datasets"""
    
    def __init__(self, output_dir: str = "data/raw"):
        """
        Initialize Kaggle downloader
        
        Args:
            output_dir: Directory to save downloaded files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.credentials_file = Path.home() / ".kaggle" / "kaggle.json"
        
    def setup_kaggle_credentials(self, api_key: str, username: str) -> bool:
        """
        Setup Kaggle API credentials
        
        Args:
            api_key: Kaggle API key from account
            username: Kaggle username
            
        Returns:
            bool: True if credentials setup successful
        """
        try:
            credentials_dir = self.credentials_file.parent
            credentials_dir.mkdir(parents=True, exist_ok=True)
            
            credentials = {
                "username": username,
                "key": api_key
            }
            
            with open(self.credentials_file, 'w') as f:
                json.dump(credentials, f)
            
            # Set proper permissions on Linux/Mac
            os.chmod(self.credentials_file, 0o600)
            
            logger.info("✓ Kaggle credentials configured successfully")
            return True
            
        except Exception as e:
            logger.error(f"✗ Failed to setup Kaggle credentials: {e}")
            return False
    
    def download_dataset(self, dataset_name: str, unzip: bool = True) -> Optional[Path]:
        """
        Download a single dataset from Kaggle
        
        Args:
            dataset_name: Kaggle dataset identifier (e.g., 'username/dataset-name')
            unzip: Whether to automatically unzip downloaded files
            
        Returns:
            Path: Path to downloaded/extracted files, or None if failed
        """
        try:
            logger.info(f"→ Downloading dataset: {dataset_name}")
            
            # Run kaggle CLI command
            cmd = [
                "kaggle",
                "datasets",
                "download",
                "-d",
                dataset_name,
                "-p",
                str(self.output_dir),
                "--unzip" if unzip else ""
            ]
            
            result = subprocess.run(
                [c for c in cmd if c],  # Remove empty strings
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info(f"✓ Successfully downloaded {dataset_name}")
            logger.debug(result.stdout)
            
            return self.output_dir / dataset_name.split('/')[-1]
            
        except subprocess.CalledProcessError as e:
            logger.error(f"✗ Failed to download {dataset_name}: {e.stderr}")
            return None
        except Exception as e:
            logger.error(f"✗ Unexpected error downloading {dataset_name}: {e}")
            return None
    
    def download_multiple_datasets(self, datasets: List[Dict]) -> Dict[str, bool]:
        """
        Download multiple datasets from Kaggle
        
        Args:
            datasets: List of dicts with 'name' and optional 'unzip' key
            
        Returns:
            Dict: Status of each download {dataset_name: success}
        """
        results = {}
        
        for dataset_info in datasets:
            name = dataset_info.get('name')
            unzip = dataset_info.get('unzip', True)
            
            if name:
                success = self.download_dataset(name, unzip) is not None
                results[name] = success
        
        return results
    
    def verify_local_datasets(self) -> Dict[str, List[str]]:
        """
        Verify which datasets are already locally available
        
        Returns:
            Dict: Mapping of dataset directories to contained files
        """
        available = {}
        
        for item in self.output_dir.iterdir():
            if item.is_dir():
                files = [f.name for f in item.glob('*') if f.is_file()]
                if files:
                    available[item.name] = files
        
        if available:
            logger.info(f"✓ Found {len(available)} local datasets")
            for ds_name, files in available.items():
                logger.info(f"  - {ds_name}: {len(files)} files")
        else:
            logger.warning("⚠ No local datasets found")
        
        return available
    
    def extract_existing_zips(self) -> Dict[str, bool]:
        """
        Extract any remaining ZIP files in the output directory
        
        Returns:
            Dict: Status of each extraction {filename: success}
        """
        results = {}
        
        for zip_file in self.output_dir.glob('*.zip'):
            try:
                logger.info(f"→ Extracting: {zip_file.name}")
                
                with zipfile.ZipFile(zip_file, 'r') as zf:
                    zf.extractall(self.output_dir)
                
                results[zip_file.name] = True
                logger.info(f"✓ Extracted: {zip_file.name}")
                
            except Exception as e:
                results[zip_file.name] = False
                logger.error(f"✗ Failed to extract {zip_file.name}: {e}")
        
        return results


def run_download_pipeline(
    output_dir: str = "data/raw",
    kaggle_datasets: Optional[List[Dict]] = None,
    setup_credentials: bool = False,
    api_key: Optional[str] = None,
    username: Optional[str] = None
) -> Dict:
    """
    Execute the download pipeline
    
    Args:
        output_dir: Output directory for downloaded data
        kaggle_datasets: List of Kaggle datasets to download
        setup_credentials: Whether to setup Kaggle credentials
        api_key: Kaggle API key (if setup_credentials=True)
        username: Kaggle username (if setup_credentials=True)
        
    Returns:
        Dict: Pipeline execution results
    """
    logger.info("=" * 60)
    logger.info("STARTING DOWNLOAD PIPELINE")
    logger.info("=" * 60)
    
    downloader = KaggleDatasetDownloader(output_dir)
    results = {"success": True, "details": {}}
    
    try:
        # Setup credentials if requested
        if setup_credentials and api_key and username:
            logger.info("→ Setting up Kaggle credentials...")
            cred_success = downloader.setup_kaggle_credentials(api_key, username)
            results["details"]["credentials_setup"] = cred_success
            if not cred_success:
                logger.warning("⚠ Credentials setup failed, using existing credentials")
        
        # Extract any existing ZIP files
        logger.info("→ Extracting existing ZIP files...")
        extraction_results = downloader.extract_existing_zips()
        results["details"]["extractions"] = extraction_results
        
        # Download Kaggle datasets if provided
        if kaggle_datasets:
            logger.info(f"→ Downloading {len(kaggle_datasets)} Kaggle datasets...")
            download_results = downloader.download_multiple_datasets(kaggle_datasets)
            results["details"]["downloads"] = download_results
        
        # Verify available datasets
        logger.info("→ Verifying available datasets...")
        available = downloader.verify_local_datasets()
        results["details"]["available_datasets"] = available
        results["details"]["total_datasets"] = len(available)
        
        if available:
            logger.info(f"✓ DOWNLOAD PIPELINE COMPLETED: {len(available)} datasets ready")
        else:
            logger.warning("⚠ DOWNLOAD PIPELINE COMPLETED: No datasets available")
        
    except Exception as e:
        logger.error(f"✗ DOWNLOAD PIPELINE FAILED: {e}")
        results["success"] = False
        results["error"] = str(e)
    
    logger.info("=" * 60)
    return results


if __name__ == "__main__":
    # Example usage
    example_datasets = [
        {"name": "sakshipingle/australian-property-data", "unzip": True},
        # Add more as needed
    ]
    
    results = run_download_pipeline(
        output_dir="data/raw",
        kaggle_datasets=example_datasets
    )
    
    print(json.dumps(results, indent=2, default=str))
