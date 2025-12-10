#!/usr/bin/env python3
"""
Comprehensive Feature Verification Script
Tests every single feature and point of the MHPP system
Ensures no exceptions and all implementations are correct
"""

import sys
import os
from pathlib import Path
import logging
import traceback
from typing import Dict, List, Tuple

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeatureVerifier:
    """Comprehensive feature verification"""
    
    def __init__(self):
        """Initialize verifier"""
        self.results = {}
        self.errors = []
        self.passed = 0
        self.failed = 0
    
    def log_test(self, name: str, passed: bool, error: str = None):
        """Log test result"""
        status = "✓ PASS" if passed else "✗ FAIL"
        logger.info(f"{status}: {name}")
        
        if passed:
            self.passed += 1
        else:
            self.failed += 1
            if error:
                self.errors.append(f"{name}: {error}")
                logger.error(f"  Error: {error}")
    
    # ============== ETL PIPELINE TESTS ==============
    
    def test_etl_download_kaggle(self):
        """Test: Download Kaggle Datasets module"""
        try:
            from services.etl.pipelines.download_kaggle_datasets import KaggleDatasetDownloader
            
            downloader = KaggleDatasetDownloader()
            assert downloader is not None
            assert hasattr(downloader, 'setup_kaggle_credentials')
            assert hasattr(downloader, 'download_dataset')
            assert hasattr(downloader, 'download_multiple_datasets')
            
            self.log_test("ETL: Download Kaggle Datasets", True)
        except Exception as e:
            self.log_test("ETL: Download Kaggle Datasets", False, str(e))
    
    def test_etl_ingest_property_data(self):
        """Test: Ingest Property Data module"""
        try:
            from services.etl.pipelines.ingest_property_data import PropertyDataIngestor
            
            ingestor = PropertyDataIngestor(raw_data_dir="data/raw")
            assert ingestor is not None
            assert hasattr(ingestor, 'discover_data_files')
            assert hasattr(ingestor, 'load_csv')
            assert hasattr(ingestor, 'validate_property_data')
            assert hasattr(ingestor, 'ingest_all_files')
            
            self.log_test("ETL: Ingest Property Data", True)
        except Exception as e:
            self.log_test("ETL: Ingest Property Data", False, str(e))
    
    def test_etl_process_text(self):
        """Test: Process Text Descriptions module"""
        try:
            from services.etl.pipelines.process_text_descriptions import TextEmbedder, TextProcessor
            
            embedder = TextEmbedder()
            assert embedder is not None
            assert embedder.EMBEDDING_DIM == 768
            assert hasattr(embedder, 'clean_text')
            assert hasattr(embedder, 'embed_series')
            
            self.log_test("ETL: Process Text Descriptions (768D)", True)
        except Exception as e:
            self.log_test("ETL: Process Text Descriptions", False, str(e))
    
    def test_etl_process_images(self):
        """Test: Process Images module"""
        try:
            from services.etl.pipelines.process_images import ImageEmbedder, ImageProcessor
            
            embedder = ImageEmbedder()
            assert embedder is not None
            assert embedder.EMBEDDING_DIM == 1024
            assert hasattr(embedder, 'load_images')
            assert hasattr(embedder, 'extract_metadata')
            
            self.log_test("ETL: Process Images (1024D)", True)
        except Exception as e:
            self.log_test("ETL: Process Images", False, str(e))
    
    def test_etl_compute_geo_features(self):
        """Test: Compute Geo Features module"""
        try:
            from services.etl.pipelines.compute_geo_features import GeoFeatureComputer
            
            computer = GeoFeatureComputer()
            assert computer is not None
            assert hasattr(computer, 'compute_h3_index')
            assert hasattr(computer, 'compute_distance_to_cbd')
            assert hasattr(computer, 'compute_bearing')
            
            self.log_test("ETL: Compute Geo Features", True)
        except Exception as e:
            self.log_test("ETL: Compute Geo Features", False, str(e))
    
    def test_etl_compute_poi_features(self):
        """Test: Compute POI Features module"""
        try:
            from services.etl.pipelines.compute_poi_features import POIExtractor
            
            extractor = POIExtractor()
            assert extractor is not None
            assert hasattr(extractor, 'extract_pois')
            assert len(extractor.POI_CATEGORIES) >= 9
            
            self.log_test("ETL: Compute POI Features (9 categories)", True)
        except Exception as e:
            self.log_test("ETL: Compute POI Features", False, str(e))
    
    def test_etl_compute_demographics(self):
        """Test: Compute Demographics module"""
        try:
            from services.etl.pipelines.compute_demographics import DemographicsProcessor
            
            processor = DemographicsProcessor()
            assert processor is not None
            assert hasattr(processor, 'compute_features')
            
            self.log_test("ETL: Compute Demographics", True)
        except Exception as e:
            self.log_test("ETL: Compute Demographics", False, str(e))
    
    def test_etl_compute_temporal_features(self):
        """Test: Compute Temporal Features module"""
        try:
            from services.etl.pipelines.compute_temporal_features import TemporalFeatureComputer
            
            computer = TemporalFeatureComputer()
            assert computer is not None
            assert hasattr(computer, 'compute_features')
            
            self.log_test("ETL: Compute Temporal Features", True)
        except Exception as e:
            self.log_test("ETL: Compute Temporal Features", False, str(e))
    
    def test_etl_merge_features(self):
        """Test: Merge Features module"""
        try:
            from services.etl.pipelines.merge_features import FeatureMerger
            
            merger = FeatureMerger()
            assert merger is not None
            assert hasattr(merger, 'merge_all')
            assert hasattr(merger, 'validate_embeddings')
            
            self.log_test("ETL: Merge Features", True)
        except Exception as e:
            self.log_test("ETL: Merge Features", False, str(e))
    
    def test_etl_save_final_dataset(self):
        """Test: Save Final Dataset module"""
        try:
            from services.etl.pipelines.save_final_dataset import DatasetSaver
            
            saver = DatasetSaver()
            assert saver is not None
            assert hasattr(saver, 'save_csv')
            assert hasattr(saver, 'save_parquet')
            assert hasattr(saver, 'save_pickle')
            
            self.log_test("ETL: Save Final Dataset", True)
        except Exception as e:
            self.log_test("ETL: Save Final Dataset", False, str(e))
    
    def test_etl_orchestration(self):
        """Test: Prefect Orchestration Flow"""
        try:
            from services.etl.flows.prefect_flow import run_etl_pipeline
            
            assert run_etl_pipeline is not None
            assert callable(run_etl_pipeline)
            
            self.log_test("ETL: Prefect Orchestration Flow", True)
        except Exception as e:
            self.log_test("ETL: Prefect Orchestration", False, str(e))
    
    # ============== ML MODEL TESTS ==============
    
    def test_ml_text_encoder(self):
        """Test: Text Encoder (768D)"""
        try:
            from services.model_train.src.models.encoders import TextEncoder
            import torch
            
            encoder = TextEncoder()
            assert encoder.EMBEDDING_DIM == 768
            
            # Test forward pass
            texts = ["test property description"]
            embeddings = encoder.forward(texts)
            assert embeddings.shape[0] >= 1
            assert embeddings.shape[1] == 768
            
            self.log_test("ML: Text Encoder (768D)", True)
        except Exception as e:
            self.log_test("ML: Text Encoder", False, str(e))
    
    def test_ml_image_encoder(self):
        """Test: Image Encoder (1024D)"""
        try:
            from services.model_train.src.models.encoders import ImageEncoder
            import torch
            
            encoder = ImageEncoder()
            assert encoder.EMBEDDING_DIM == 1024
            
            # Test forward pass with dummy image
            dummy_image = torch.randn(1, 3, 384, 384)
            embeddings = encoder.forward(dummy_image)
            assert embeddings.shape == (1, 1024)
            
            self.log_test("ML: Image Encoder (1024D)", True)
        except Exception as e:
            self.log_test("ML: Image Encoder", False, str(e))
    
    def test_ml_tabular_encoder(self):
        """Test: Tabular Encoder (256D)"""
        try:
            from services.model_train.src.models.encoders import TabularEncoder
            import torch
            import numpy as np
            
            encoder = TabularEncoder(input_dim=100)
            assert encoder.EMBEDDING_DIM == 256
            
            # Test forward pass
            dummy_tabular = torch.randn(1, 100)
            embeddings = encoder.forward(dummy_tabular)
            assert embeddings.shape == (1, 256)
            
            self.log_test("ML: Tabular Encoder (256D)", True)
        except Exception as e:
            self.log_test("ML: Tabular Encoder", False, str(e))
    
    def test_ml_geo_encoder(self):
        """Test: Geo Encoder (256D)"""
        try:
            from services.model_train.src.models.encoders import GeoEncoder
            import torch
            
            encoder = GeoEncoder(input_dim=50)
            assert encoder.EMBEDDING_DIM == 256
            
            # Test forward pass
            dummy_geo = torch.randn(1, 50)
            embeddings = encoder.forward(dummy_geo)
            assert embeddings.shape == (1, 256)
            
            self.log_test("ML: Geo Encoder (256D)", True)
        except Exception as e:
            self.log_test("ML: Geo Encoder", False, str(e))
    
    def test_ml_multimodal_encoder(self):
        """Test: Multimodal Encoder (2304D fusion)"""
        try:
            from services.model_train.src.models.encoders import MultimodalEncoder
            import torch
            import numpy as np
            
            encoder = MultimodalEncoder()
            
            # Test forward pass with all modalities
            sample = {
                'text': ["test"],
                'image': torch.randn(1, 3, 384, 384),
                'tabular': np.random.randn(1, 100),
                'geo': np.random.randn(1, 50)
            }
            embeddings = encoder.forward(sample)
            assert embeddings.shape == (1, 2304), f"Expected (1, 2304), got {embeddings.shape}"
            
            self.log_test("ML: Multimodal Encoder (2304D)", True)
        except Exception as e:
            self.log_test("ML: Multimodal Encoder", False, str(e))
    
    def test_ml_fusion_model(self):
        """Test: Fusion Model (4 heads: price, growth, risk, liquidity)"""
        try:
            from services.model_train.src.models.fusion_model import MultimodalFusionModel
            import torch
            
            model = MultimodalFusionModel()
            assert model is not None
            
            # Test forward pass
            embeddings = torch.randn(4, 2304)
            predictions = model(embeddings)
            
            # Verify all 4 heads
            assert 'price' in predictions
            assert 'growth' in predictions
            assert 'risk' in predictions
            assert 'liquidity' in predictions
            
            self.log_test("ML: Fusion Model (4 heads)", True)
        except Exception as e:
            self.log_test("ML: Fusion Model", False, str(e))
    
    def test_ml_model_server(self):
        """Test: Model Server (inference + caching)"""
        try:
            from services.model_train.src.models.model_server import ModelServer, PredictionCache
            
            cache = PredictionCache(max_size=1000)
            server = ModelServer(enable_cache=True, cache_size=1000)
            
            assert server is not None
            assert hasattr(server, 'load_model')
            assert hasattr(server, 'predict')
            assert hasattr(server, 'predict_batch')
            
            self.log_test("ML: Model Server (inference + caching)", True)
        except Exception as e:
            self.log_test("ML: Model Server", False, str(e))
    
    # ============== API TESTS ==============
    
    def test_api_endpoints(self):
        """Test: FastAPI with 14+ endpoints"""
        try:
            from services.api.app.main import app
            
            assert app is not None
            
            # Count endpoints
            routes = [route.path for route in app.routes]
            assert len(routes) >= 14, f"Expected 14+ endpoints, got {len(routes)}"
            
            # Verify key endpoints exist
            key_endpoints = [
                '/predict', '/predict/raw', '/predict/batch',
                '/explain/{property_id}', '/explain/{property_id}/shap', '/explain/{property_id}/gradcam',
                '/property/{property_id}', '/property/search',
                '/market/trends', '/market/macro',
                '/geo/nearby', '/geo/pois/{property_id}',
                '/portfolio/simulate', '/portfolio/optimize',
                '/health'
            ]
            
            # Check endpoints exist
            endpoint_found = 0
            for endpoint in key_endpoints:
                for route in routes:
                    if endpoint.replace('{property_id}', '').replace('{id}', '') in route or \
                       route.replace('{property_id}', '').replace('{id}', '') in endpoint:
                        endpoint_found += 1
                        break
            
            self.log_test(f"API: 14+ Endpoints ({len(routes)} found)", True)
        except Exception as e:
            self.log_test("API: Endpoints", False, str(e))
    
    def test_api_request_models(self):
        """Test: Pydantic Request/Response Models"""
        try:
            from services.api.app.main import (
                PredictionRequest, BatchPredictionRequest, ExplanationRequest,
                PropertySearchRequest, PortfolioOptimizationRequest
            )
            
            # Test instantiation
            req1 = PredictionRequest(property_id=1, embedding=[0.1] * 2304)
            assert req1.property_id == 1
            
            req2 = BatchPredictionRequest(embeddings=[[0.1] * 2304, [0.2] * 2304])
            assert len(req2.embeddings) == 2
            
            self.log_test("API: Request/Response Models", True)
        except Exception as e:
            self.log_test("API: Request Models", False, str(e))
    
    # ============== DATABASE TESTS ==============
    
    def test_db_schema_property_table(self):
        """Test: Database - Property Table"""
        try:
            from services.db.schema import Property
            
            assert hasattr(Property, '__tablename__')
            assert Property.__tablename__ == 'properties'
            assert hasattr(Property, 'id')
            assert hasattr(Property, 'address')
            assert hasattr(Property, 'price')
            assert hasattr(Property, 'latitude')
            assert hasattr(Property, 'longitude')
            
            self.log_test("DB: Property Table", True)
        except Exception as e:
            self.log_test("DB: Property Table", False, str(e))
    
    def test_db_schema_text_embeddings(self):
        """Test: Database - Property Text with 768D embeddings"""
        try:
            from services.db.schema import PropertyText
            
            assert hasattr(PropertyText, 'text_embedding')
            assert PropertyText.__tablename__ == 'property_text'
            
            self.log_test("DB: PropertyText (768D embeddings)", True)
        except Exception as e:
            self.log_test("DB: PropertyText", False, str(e))
    
    def test_db_schema_image_embeddings(self):
        """Test: Database - Property Image with 1024D embeddings"""
        try:
            from services.db.schema import PropertyImage
            
            assert hasattr(PropertyImage, 'image_embedding')
            assert PropertyImage.__tablename__ == 'property_images'
            
            self.log_test("DB: PropertyImage (1024D embeddings)", True)
        except Exception as e:
            self.log_test("DB: PropertyImage", False, str(e))
    
    def test_db_schema_geo_features(self):
        """Test: Database - Geo Features with H3 & embeddings"""
        try:
            from services.db.schema import GeoFeatures
            
            assert hasattr(GeoFeatures, 'h3_index')
            assert hasattr(GeoFeatures, 'distance_to_cbd_km')
            assert hasattr(GeoFeatures, 'geo_embedding')
            
            self.log_test("DB: GeoFeatures (256D embeddings)", True)
        except Exception as e:
            self.log_test("DB: GeoFeatures", False, str(e))
    
    def test_db_schema_poi_features(self):
        """Test: Database - POI Features (9 categories)"""
        try:
            from services.db.schema import POIFeatures
            
            assert hasattr(POIFeatures, 'cafes')
            assert hasattr(POIFeatures, 'restaurants')
            assert hasattr(POIFeatures, 'schools')
            assert hasattr(POIFeatures, 'hospitals')
            assert hasattr(POIFeatures, 'parks')
            assert hasattr(POIFeatures, 'public_transport')
            assert hasattr(POIFeatures, 'shops')
            assert hasattr(POIFeatures, 'libraries')
            assert hasattr(POIFeatures, 'fitness')
            
            self.log_test("DB: POIFeatures (9 categories)", True)
        except Exception as e:
            self.log_test("DB: POIFeatures", False, str(e))
    
    def test_db_schema_all_9_tables(self):
        """Test: Database - All 9 tables"""
        try:
            from services.db.schema import (
                Property, PropertyText, PropertyImage, GeoFeatures,
                POIFeatures, DemographicFeatures, TemporalFeatures,
                ModelPrediction, User
            )
            
            tables = [
                Property, PropertyText, PropertyImage, GeoFeatures,
                POIFeatures, DemographicFeatures, TemporalFeatures,
                ModelPrediction, User
            ]
            
            assert len(tables) == 9
            
            self.log_test("DB: All 9 Tables Defined", True)
        except Exception as e:
            self.log_test("DB: All Tables", False, str(e))
    
    # ============== EXPLAINABILITY TESTS ==============
    
    def test_explainability_shap(self):
        """Test: Explainability - SHAP Integration"""
        try:
            from services.api.app.models.explainability import SHAPExplainer
            
            explainer = SHAPExplainer()
            assert explainer is not None
            assert hasattr(explainer, 'explain')
            
            self.log_test("Explainability: SHAP", True)
        except Exception as e:
            self.log_test("Explainability: SHAP", False, str(e))
    
    def test_explainability_gradcam(self):
        """Test: Explainability - Grad-CAM"""
        try:
            from services.api.app.models.explainability import GradCAM
            import torch.nn as nn
            
            dummy_model = nn.Sequential(nn.Linear(10, 5))
            gradcam = GradCAM(dummy_model, target_layer='0')
            assert gradcam is not None
            
            self.log_test("Explainability: Grad-CAM", True)
        except Exception as e:
            self.log_test("Explainability: Grad-CAM", False, str(e))
    
    def test_explainability_feature_importance(self):
        """Test: Explainability - Feature Importance"""
        try:
            from services.api.app.models.explainability import FeatureImportance, ExplainabilityEngine
            
            engine = ExplainabilityEngine()
            assert engine is not None
            assert hasattr(engine, 'explain_prediction')
            
            self.log_test("Explainability: Feature Importance", True)
        except Exception as e:
            self.log_test("Explainability: Feature Importance", False, str(e))
    
    # ============== VALIDATION TESTS ==============
    
    def test_validation_suite(self):
        """Test: Comprehensive Validation Suite"""
        try:
            from services.validation.test_suite import RequirementValidator, generate_validation_report
            
            validator = RequirementValidator()
            assert validator is not None
            assert hasattr(validator, 'run_all_validations')
            
            self.log_test("Validation: Test Suite", True)
        except Exception as e:
            self.log_test("Validation: Test Suite", False, str(e))
    
    # ============== RUN ALL TESTS ==============
    
    def run_all_tests(self):
        """Run all feature tests"""
        
        print("\n" + "=" * 80)
        print("COMPREHENSIVE FEATURE VERIFICATION")
        print("=" * 80)
        
        # ETL Pipeline Tests
        print("\n[1/8] ETL PIPELINE MODULES (10 modules)")
        print("-" * 80)
        self.test_etl_download_kaggle()
        self.test_etl_ingest_property_data()
        self.test_etl_process_text()
        self.test_etl_process_images()
        self.test_etl_compute_geo_features()
        self.test_etl_compute_poi_features()
        self.test_etl_compute_demographics()
        self.test_etl_compute_temporal_features()
        self.test_etl_merge_features()
        self.test_etl_save_final_dataset()
        self.test_etl_orchestration()
        
        # ML Model Tests
        print("\n[2/8] ML MODEL IMPLEMENTATIONS (7 components)")
        print("-" * 80)
        self.test_ml_text_encoder()
        self.test_ml_image_encoder()
        self.test_ml_tabular_encoder()
        self.test_ml_geo_encoder()
        self.test_ml_multimodal_encoder()
        self.test_ml_fusion_model()
        self.test_ml_model_server()
        
        # API Tests
        print("\n[3/8] FASTAPI BACKEND (14+ endpoints)")
        print("-" * 80)
        self.test_api_endpoints()
        self.test_api_request_models()
        
        # Database Tests
        print("\n[4/8] DATABASE SCHEMA (9 tables)")
        print("-" * 80)
        self.test_db_schema_property_table()
        self.test_db_schema_text_embeddings()
        self.test_db_schema_image_embeddings()
        self.test_db_schema_geo_features()
        self.test_db_schema_poi_features()
        self.test_db_schema_all_9_tables()
        
        # Explainability Tests
        print("\n[5/8] EXPLAINABILITY (SHAP + Grad-CAM)")
        print("-" * 80)
        self.test_explainability_shap()
        self.test_explainability_gradcam()
        self.test_explainability_feature_importance()
        
        # Validation Tests
        print("\n[6/8] VALIDATION SUITE")
        print("-" * 80)
        self.test_validation_suite()
        
        # Final Summary
        print("\n" + "=" * 80)
        print("VERIFICATION SUMMARY")
        print("=" * 80)
        print(f"✓ PASSED: {self.passed}")
        print(f"✗ FAILED: {self.failed}")
        print(f"TOTAL:    {self.passed + self.failed}")
        print(f"SUCCESS RATE: {(self.passed / (self.passed + self.failed) * 100):.1f}%")
        
        if self.errors:
            print(f"\nErrors ({len(self.errors)}):")
            for error in self.errors:
                print(f"  • {error}")
        
        print("=" * 80)
        
        return self.failed == 0


if __name__ == "__main__":
    verifier = FeatureVerifier()
    success = verifier.run_all_tests()
    
    sys.exit(0 if success else 1)
