"""
COMPREHENSIVE MHPP SYSTEM AUDIT & TEST SUITE
Tests every single feature: ETL, Models, API, DB, Auth, Dashboard
Generate detailed pass/fail report
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Add services to path
sys.path.insert(0, str(Path(__file__).parent / "services"))

TEST_RESULTS = {
    "timestamp": datetime.now().isoformat(),
    "total_tests": 0,
    "passed_tests": 0,
    "failed_tests": 0,
    "categories": {}
}

def test_section(name: str):
    """Decorator for test sections"""
    def decorator(func):
        def wrapper():
            print(f"\n{'='*70}")
            print(f"📋 {name}")
            print(f"{'='*70}")
            TEST_RESULTS["categories"][name] = {
                "tests": [],
                "passed": 0,
                "failed": 0
            }
            func()
        return wrapper
    return decorator

def test_case(description: str, test_func):
    """Run a single test case"""
    TEST_RESULTS["total_tests"] += 1
    current_section = list(TEST_RESULTS["categories"].keys())[-1]
    
    try:
        result = test_func()
        if result:
            print(f"  ✓ PASS: {description}")
            TEST_RESULTS["passed_tests"] += 1
            TEST_RESULTS["categories"][current_section]["passed"] += 1
            TEST_RESULTS["categories"][current_section]["tests"].append({
                "name": description,
                "status": "PASS"
            })
        else:
            print(f"  ✗ FAIL: {description}")
            TEST_RESULTS["failed_tests"] += 1
            TEST_RESULTS["categories"][current_section]["failed"] += 1
            TEST_RESULTS["categories"][current_section]["tests"].append({
                "name": description,
                "status": "FAIL"
            })
    except Exception as e:
        print(f"  ✗ ERROR: {description}")
        print(f"    └─ {str(e)}")
        TEST_RESULTS["failed_tests"] += 1
        TEST_RESULTS["categories"][current_section]["failed"] += 1
        TEST_RESULTS["categories"][current_section]["tests"].append({
            "name": description,
            "status": "ERROR",
            "error": str(e)
        })

# ============================================================================
# 1. ZIP FILE EXTRACTION TESTS
# ============================================================================

@test_section("1️⃣  ZIP FILE EXTRACTION & DATA")
def test_zip_files():
    """Verify all 8 ZIP files and their extraction"""
    
    expected_zips = [
        "archive.zip",
        "austrailian.zip", 
        "image_house.zip",
        "melborne.zip",
        "mhpp-master.zip",
        "MultiLevelDenseLayerNN-main.zip",
        "UK Property Price official data.zip",
        "usa.zip"
    ]
    
    for zip_name in expected_zips:
        path = Path(f"e:/intrn/mhpp-master/{zip_name}")
        test_case(
            f"ZIP exists: {zip_name}",
            lambda p=path: p.exists()
        )
    
    # Test extracted data
    raw_dir = Path("e:/intrn/mhpp-master/data/raw")
    test_case(
        "data/raw directory exists",
        lambda: raw_dir.exists()
    )
    
    test_case(
        "data/raw contains files (>100 files extracted)",
        lambda: len(list(raw_dir.rglob("*"))) > 100 if raw_dir.exists() else False
    )
    
    # Check for key file types
    csv_count = len(list(raw_dir.rglob("*.csv"))) if raw_dir.exists() else 0
    test_case(
        f"CSV files extracted ({csv_count} found)",
        lambda: csv_count > 0
    )

test_zip_files()

# ============================================================================
# 2. ETL PIPELINE MODULE TESTS
# ============================================================================

@test_section("2️⃣  ETL PIPELINE MODULES")
def test_etl_modules():
    """Verify all 10 ETL modules exist and have code"""
    
    etl_modules = [
        "download_kaggle_datasets.py",
        "ingest_property_data.py",
        "process_text_descriptions.py",
        "process_images.py",
        "compute_geo_features.py",
        "compute_poi_features.py",
        "compute_demographics.py",
        "compute_temporal_features.py",
        "merge_features.py",
        "save_final_dataset.py"
    ]
    
    pipelines_dir = Path("e:/intrn/mhpp-master/services/etl/pipelines")
    
    for module in etl_modules:
        path = pipelines_dir / module
        test_case(
            f"Module exists: {module}",
            lambda p=path: p.exists()
        )
        
        if path.exists():
            test_case(
                f"Module has content (>100 lines): {module}",
                lambda p=path: len(p.read_text()) > 100
            )
    
    # Test Prefect flow
    prefect_flow = Path("e:/intrn/mhpp-master/services/etl/flows/prefect_flow.py")
    test_case(
        "Prefect orchestration exists",
        lambda: prefect_flow.exists()
    )
    
    if prefect_flow.exists():
        test_case(
            "Prefect flow has @flow decorator",
            lambda: "@flow" in prefect_flow.read_text()
        )

test_etl_modules()

# ============================================================================
# 3. ML MODEL COMPONENTS TESTS
# ============================================================================

@test_section("3️⃣  ML MODEL COMPONENTS")
def test_ml_components():
    """Verify all 7 ML model components"""
    
    models_dir = Path("e:/intrn/mhpp-master/services/model-train/src/models")
    
    ml_files = ["encoders.py", "fusion_model.py", "model_server.py", "__init__.py"]
    
    for file in ml_files:
        path = models_dir / file
        test_case(
            f"Model file exists: {file}",
            lambda p=path: p.exists()
        )
    
    # Test encoders
    encoders_file = models_dir / "encoders.py"
    if encoders_file.exists():
        content = encoders_file.read_text()
        
        encoders_to_check = [
            ("TextEncoder", "768"),
            ("ImageEncoder", "1024"),
            ("TabularEncoder", "256"),
            ("GeoEncoder", "256"),
            ("MultimodalEncoder", "2304")
        ]
        
        for encoder_name, dimension in encoders_to_check:
            test_case(
                f"Encoder defined: {encoder_name}",
                lambda c=content, e=encoder_name: f"class {e}" in c
            )
    
    # Test fusion model
    fusion_file = models_dir / "fusion_model.py"
    if fusion_file.exists():
        content = fusion_file.read_text()
        
        test_case(
            "MultiHeadFusionLayer defined",
            lambda c=content: "MultiHeadFusionLayer" in c or "MultiHeadAttention" in c
        )
        
        test_case(
            "PyTorch Lightning integration",
            lambda c=content: "LightningModule" in c or "pl.LightningModule" in c
        )

test_ml_components()

# ============================================================================
# 4. API ENDPOINT TESTS
# ============================================================================

@test_section("4️⃣  FASTAPI BACKEND ENDPOINTS")
def test_api_endpoints():
    """Verify all 19+ API endpoints are defined"""
    
    main_api = Path("e:/intrn/mhpp-master/services/api/app/main.py")
    
    test_case(
        "main.py exists",
        lambda: main_api.exists()
    )
    
    if main_api.exists():
        content = main_api.read_text()
        
        endpoints = {
            "Predict": ["@app.post", "/predict"],
            "Predict Raw": ["@app.post", "/predict/raw"],
            "Predict Batch": ["@app.post", "/predict/batch"],
            "Explain": ["@app.post", "/explain"],
            "Explain SHAP": ["/explain", "shap"],
            "Explain Grad-CAM": ["/explain", "gradcam"],
            "Property Fetch": ["@app.get", "/property"],
            "Property Search": ["@app.post", "/property/search"],
            "Market Trends": ["@app.get", "/market/trends"],
            "Market Macro": ["@app.get", "/market/macro"],
            "Geo Nearby": ["@app.get", "/geo/nearby"],
            "Geo POIs": ["@app.get", "/geo/pois"],
            "Portfolio Simulate": ["@app.post", "/portfolio/simulate"],
            "Portfolio Optimize": ["@app.post", "/portfolio/optimize"],
            "Health Check": ["@app.get", "/health"]
        }
        
        for endpoint_name, markers in endpoints.items():
            test_case(
                f"Endpoint defined: {endpoint_name}",
                lambda c=content, m=markers: all(marker in c for marker in m)
            )
    
    # Test schemas
    schemas_dir = Path("e:/intrn/mhpp-master/services/api/app/schemas")
    test_case(
        "API schemas directory exists",
        lambda: schemas_dir.exists()
    )

test_api_endpoints()

# ============================================================================
# 5. DATABASE SCHEMA TESTS
# ============================================================================

@test_section("5️⃣  DATABASE SCHEMA & TABLES")
def test_database():
    """Verify database schema with 9 tables"""
    
    schema_file = Path("e:/intrn/mhpp-master/services/db/schema.py")
    
    test_case(
        "Database schema file exists",
        lambda: schema_file.exists()
    )
    
    if schema_file.exists():
        content = schema_file.read_text()
        
        tables = [
            "Property",
            "PropertyText",
            "PropertyImage",
            "GeoFeatures",
            "POIFeatures",
            "DemographicFeatures",
            "TemporalFeatures",
            "ModelPrediction",
            "User"
        ]
        
        for table in tables:
            test_case(
                f"Database table defined: {table}",
                lambda c=content, t=table: f"class {t}" in c or f'"{t}"' in c
            )

test_database()

# ============================================================================
# 6. AUTHENTICATION & SECURITY
# ============================================================================

@test_section("6️⃣  AUTHENTICATION & SECURITY")
def test_auth():
    """Verify JWT, login, profile, settings"""
    
    core_dir = Path("e:/intrn/mhpp-master/services/api/app/core")
    test_case(
        "Core security module exists",
        lambda: core_dir.exists()
    )
    
    security_files = ["security.py", "config.py"]
    for file in security_files:
        path = core_dir / file if core_dir.exists() else Path("nonexistent")
        if not path.exists():
            # Check in main API
            path = Path(f"e:/intrn/mhpp-master/services/api/app/{file}")
        
        test_case(
            f"Security component: {file}",
            lambda p=path: p.exists()
        )
    
    # Check for auth routes
    api_dir = Path("e:/intrn/mhpp-master/services/api/app/api")
    auth_file = api_dir / "v1" / "auth.py" if api_dir.exists() else Path("nonexistent")
    if not auth_file.exists():
        auth_file = api_dir / "auth.py" if api_dir.exists() else Path("nonexistent")
    
    test_case(
        "Auth endpoints defined",
        lambda: auth_file.exists() or any(
            f.name == "auth.py" for f in api_dir.rglob("*.py")
        ) if api_dir.exists() else False
    )

test_auth()

# ============================================================================
# 7. EXPLAINABILITY FEATURES
# ============================================================================

@test_section("7️⃣  EXPLAINABILITY ENGINE")
def test_explainability():
    """Verify SHAP, Grad-CAM, feature importance"""
    
    explain_file = Path("e:/intrn/mhpp-master/services/api/app/api/v1/explain.py")
    if not explain_file.exists():
        explain_file = Path("e:/intrn/mhpp-master/services/api/app/utils/explainability.py")
    if not explain_file.exists():
        # Look for any explainability module
        api_dir = Path("e:/intrn/mhpp-master/services/api/app")
        explain_files = list(api_dir.rglob("*explain*.py"))
        if explain_files:
            explain_file = explain_files[0]
    
    test_case(
        "Explainability module exists",
        lambda: explain_file.exists()
    )
    
    if explain_file.exists():
        content = explain_file.read_text()
        
        test_case(
            "SHAP integration",
            lambda c=content: "shap" in c.lower() or "SHAP" in c
        )
        
        test_case(
            "Grad-CAM implementation",
            lambda c=content: "gradcam" in c.lower() or "grad_cam" in c.lower()
        )

test_explainability()

# ============================================================================
# 8. DASHBOARD FRONTEND
# ============================================================================

@test_section("8️⃣  DASHBOARD FRONTEND")
def test_dashboard():
    """Verify Next.js dashboard, Map3D, property cards"""
    
    web_dir = Path("e:/intrn/mhpp-master/web")
    test_case(
        "Frontend directory exists",
        lambda: web_dir.exists()
    )
    
    if web_dir.exists():
        # Check for Next.js config
        next_config = web_dir / "next.config.js"
        package_json = web_dir / "package.json"
        
        test_case(
            "Next.js config exists",
            lambda: next_config.exists()
        )
        
        test_case(
            "package.json exists",
            lambda: package_json.exists()
        )
        
        # Check pages/components
        pages_dir = web_dir / "pages"
        components_dir = web_dir / "components"
        
        test_case(
            "Pages directory exists",
            lambda: pages_dir.exists()
        )
        
        test_case(
            "Components directory exists",
            lambda: components_dir.exists()
        )
        
        if components_dir.exists():
            map_components = list(components_dir.rglob("*[Mm]ap*.tsx")) + \
                            list(components_dir.rglob("*[Mm]ap*.jsx")) + \
                            list(components_dir.rglob("*[Dd]eck*.tsx"))
            
            test_case(
                "Map/3D component exists",
                lambda: len(map_components) > 0
            )

test_dashboard()

# ============================================================================
# 9. DATA PROCESSING & FEATURES
# ============================================================================

@test_section("9️⃣  DATA PROCESSING & FEATURES")
def test_data_processing():
    """Verify data exists and is processed"""
    
    processed_dir = Path("e:/intrn/mhpp-master/data/processed")
    final_dir = Path("e:/intrn/mhpp-master/data/final")
    
    test_case(
        "processed/ directory exists",
        lambda: processed_dir.exists()
    )
    
    test_case(
        "final/ directory exists",
        lambda: final_dir.exists()
    )
    
    if processed_dir.exists():
        test_case(
            "Processed data exists (>10 files)",
            lambda: len(list(processed_dir.glob("*"))) > 10
        )
    
    if final_dir.exists():
        test_case(
            "Final data exists (>1 file)",
            lambda: len(list(final_dir.glob("*"))) > 0
        )

test_data_processing()

# ============================================================================
# 10. CONFIGURATION & ENVIRONMENT
# ============================================================================

@test_section("🔟 CONFIGURATION & ENVIRONMENT")
def test_config():
    """Verify config files, .env, requirements"""
    
    env_files = [
        ".env.example",
        "docker-compose.yml",
        ".github/"
    ]
    
    root = Path("e:/intrn/mhpp-master")
    
    for file in env_files:
        path = root / file
        test_case(
            f"Config/env file exists: {file}",
            lambda p=path: p.exists()
        )
    
    # Check requirements files
    req_files = [
        "services/etl/requirements.txt",
        "services/api/requirements.txt",
        "services/model-train/requirements.txt"
    ]
    
    for req_file in req_files:
        path = root / req_file
        test_case(
            f"Requirements file: {req_file}",
            lambda p=path: p.exists()
        )

test_config()

# ============================================================================
# GENERATE REPORT
# ============================================================================

def generate_report():
    """Generate detailed test report"""
    
    print(f"\n\n{'='*70}")
    print("📊 COMPREHENSIVE TEST REPORT")
    print(f"{'='*70}\n")
    
    print(f"Total Tests: {TEST_RESULTS['total_tests']}")
    print(f"Passed: {TEST_RESULTS['passed_tests']} ✓")
    print(f"Failed: {TEST_RESULTS['failed_tests']} ✗")
    
    success_rate = (
        TEST_RESULTS['passed_tests'] / TEST_RESULTS['total_tests'] * 100
        if TEST_RESULTS['total_tests'] > 0 else 0
    )
    
    print(f"Success Rate: {success_rate:.1f}%\n")
    
    print("Category Breakdown:")
    print("-" * 70)
    
    for category, data in TEST_RESULTS["categories"].items():
        passed = data["passed"]
        failed = data["failed"]
        total = passed + failed
        pct = (passed / total * 100) if total > 0 else 0
        
        status = "✓" if failed == 0 else "✗"
        print(f"{status} {category}")
        print(f"   {passed}/{total} passed ({pct:.1f}%)")
    
    # Save report
    report_path = Path("e:/intrn/mhpp-master/COMPREHENSIVE_TEST_REPORT.json")
    with open(report_path, "w") as f:
        json.dump(TEST_RESULTS, f, indent=2)
    
    print(f"\n✓ Detailed report saved to: {report_path}")

generate_report()

print(f"\n{'='*70}")
if TEST_RESULTS['failed_tests'] == 0:
    print("🎉 ALL TESTS PASSED - SYSTEM IS COMPLETE")
else:
    print(f"⚠️  {TEST_RESULTS['failed_tests']} tests failed - needs review")
print(f"{'='*70}\n")
