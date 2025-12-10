#!/bin/bash
# Download sample data for development and testing

set -e

echo "Downloading MHPP sample datasets..."

# Create data directory
mkdir -p data

# Download Australian house price dataset
echo "Downloading property listings..."
# Example: could download from:
# - Kaggle: Australian property dataset
# - Zenodo: Public datasets
# - GitHub: Sample CSVs

# For now, create stub
touch data/properties.csv
touch data/listings.csv
touch data/images_metadata.csv

# Download geographic data
echo "Setting up geographic data..."
# OSM data, H3 indexes, etc.

echo "Sample data setup complete!"
echo "Next: Run scripts/seed_db.py to load into database"
