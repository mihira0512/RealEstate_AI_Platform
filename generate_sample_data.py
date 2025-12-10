import pandas as pd
import json
from pathlib import Path

# Create sample processed dataset
def generate_sample_dataset():
    """Generate sample multimodal dataset"""
    
    data = [
        {
            "id": 1,
            "address": "123 Main St, Melbourne, VIC 3000",
            "suburb": "Melbourne",
            "price": 875000,
            "bedrooms": 3,
            "bathrooms": 2,
            "latitude": -37.8136,
            "longitude": 144.9631,
            "property_type": "house",
            "text_embedding": [0.1] * 768,
            "image_embedding": [0.2] * 1024,
            "geo_embedding": [0.15] * 256,
            "tabular_embedding": [0.12] * 256,
            "combined_embedding": [0.14] * 2304,
            "h3_index": "8b3283473541fff",
            "distance_to_cbd_km": 0.5
        },
        {
            "id": 2,
            "address": "456 Park Ave, Fitzroy, VIC 3065",
            "suburb": "Fitzroy",
            "price": 650000,
            "bedrooms": 2,
            "bathrooms": 1,
            "latitude": -37.8050,
            "longitude": 144.9900,
            "property_type": "apartment",
            "text_embedding": [0.12] * 768,
            "image_embedding": [0.22] * 1024,
            "geo_embedding": [0.17] * 256,
            "tabular_embedding": [0.13] * 256,
            "combined_embedding": [0.16] * 2304,
            "h3_index": "8b3283473645fff",
            "distance_to_cbd_km": 2.3
        },
        {
            "id": 3,
            "address": "789 Oak Rd, Brighton, VIC 3186",
            "suburb": "Brighton",
            "price": 1250000,
            "bedrooms": 4,
            "bathrooms": 2,
            "latitude": -37.9100,
            "longitude": 144.9950,
            "property_type": "house",
            "text_embedding": [0.15] * 768,
            "image_embedding": [0.25] * 1024,
            "geo_embedding": [0.18] * 256,
            "tabular_embedding": [0.14] * 256,
            "combined_embedding": [0.18] * 2304,
            "h3_index": "8b3283473741fff",
            "distance_to_cbd_km": 8.2
        }
    ]
    
    # Save processed samples (with embeddings) as JSONL and CSV without embeddings for readability
    processed_dir = Path("data/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)

    # CSV without embeddings
    df = pd.DataFrame([
        {k: v for k, v in item.items() if not k.endswith('_embedding')}
        for item in data
    ])
    df.to_csv(processed_dir / "properties_clean.csv", index=False)

    # Save text/image embeddings as separate processed artifacts
    with open(processed_dir / "text_embeddings.json", "w") as f:
        json.dump([
            {"id": item["id"], "text_embedding": item["text_embedding"]}
            for item in data
        ], f, indent=2)

    with open(processed_dir / "image_embeddings.json", "w") as f:
        json.dump([
            {"id": item["id"], "image_embedding": item["image_embedding"]}
            for item in data
        ], f, indent=2)

    with open(processed_dir / "geo_features.csv", "w") as f:
        df_geo = pd.DataFrame([
            {
                "id": item["id"],
                "h3_index": item["h3_index"],
                "distance_to_cbd_km": item["distance_to_cbd_km"] if "distance_to_cbd_km" in item else None,
            }
            for item in data
        ])
        df_geo.to_csv(f, index=False)

    with open(processed_dir / "poi_features.csv", "w") as f:
        df_poi = pd.DataFrame([
            {
                "id": item["id"],
                "amenity_count": item.get("amenity_count", None)
            }
            for item in data
        ])
        df_poi.to_csv(f, index=False)

    with open(processed_dir / "temporal_trends.csv", "w") as f:
        df_temp = pd.DataFrame([
            {
                "suburb": item["suburb"],
                "year": item.get("year", 2024),
                "median_price": item["price"]
            }
            for item in data
        ])
        df_temp.to_csv(f, index=False)

    # Final combined files
    final_dir = Path("data/final")
    final_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(final_dir / "multimodal_dataset.csv", index=False)
    
    with open(final_dir / "multimodal_dataset.json", "w") as f:
        json.dump(data, f, indent=2)
    
    # Save as Parquet
    try:
        import pyarrow  # noqa: F401
        df.to_parquet("data/final/multimodal_dataset.parquet", index=False)
        parquet_path = "data/final/multimodal_dataset.parquet"
    except Exception:
        parquet_path = None
        print("⚠ Parquet export skipped (pyarrow/fastparquet not installed).")
    
    print("✓ Sample dataset created successfully")
    print(f"  - CSV: data/final/multimodal_dataset.csv")
    print(f"  - JSON: data/final/multimodal_dataset.json")
    if parquet_path:
        print(f"  - Parquet: {parquet_path}")

if __name__ == "__main__":
    generate_sample_dataset()
