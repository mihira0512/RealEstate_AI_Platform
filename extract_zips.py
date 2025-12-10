#!/usr/bin/env python3
"""
Extract all ZIP files to data/raw directory
"""

import zipfile
import os
from pathlib import Path

def extract_all_zips():
    """Extract all ZIP files to data/raw"""
    
    project_dir = Path(".")
    data_raw_dir = project_dir / "data" / "raw"
    
    # Ensure data/raw exists
    data_raw_dir.mkdir(parents=True, exist_ok=True)
    
    # List of ZIP files to extract
    zip_files = [
        "archive.zip",
        "austrailian.zip",
        "image_house.zip",
        "melborne.zip",
        "mhpp-master.zip",
        "MultiLevelDenseLayerNN-main.zip",
        "UK Property Price official data.zip",
        "usa.zip"
    ]
    
    print("=" * 70)
    print("ZIP FILE EXTRACTION UTILITY")
    print("=" * 70)
    
    success_count = 0
    failed_count = 0
    
    for zip_name in zip_files:
        zip_path = project_dir / zip_name
        
        if not zip_path.exists():
            print(f"⚠ SKIP: {zip_name} - File not found")
            continue
        
        try:
            print(f"\n→ Extracting: {zip_name}")
            print(f"  Size: {zip_path.stat().st_size / (1024*1024):.1f} MB")
            print(f"  Destination: data/raw/")
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(data_raw_dir)
            
            print(f"  ✓ SUCCESS: Extracted to {data_raw_dir}")
            success_count += 1
            
        except Exception as e:
            print(f"  ✗ FAILED: {str(e)}")
            failed_count += 1
    
    # Summary
    print("\n" + "=" * 70)
    print("EXTRACTION SUMMARY")
    print("=" * 70)
    print(f"Successfully extracted: {success_count}/{len(zip_files)}")
    print(f"Failed: {failed_count}/{len(zip_files)}")
    print(f"Output directory: {data_raw_dir.absolute()}")
    print("=" * 70)
    
    return success_count == len(zip_files)

if __name__ == "__main__":
    extract_all_zips()
