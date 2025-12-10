"""
Startup Script - Run MHPP API Server
Validates environment and starts FastAPI with uvicorn
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if environment is properly configured"""
    print("Checking environment...")
    
    # Check virtual environment
    venv_path = Path(".venv")
    if venv_path.exists():
        print("✓ Virtual environment found")
    else:
        print("⚠ Virtual environment not found - recommend creating one")
    
    # Check key dependencies
    required = ["fastapi", "uvicorn", "pydantic", "sqlalchemy"]
    missing = []
    
    for pkg in required:
        try:
            __import__(pkg)
            print(f"✓ {pkg} installed")
        except ImportError:
            print(f"✗ {pkg} NOT installed")
            missing.append(pkg)
    
    if missing:
        print("\n⚠ Missing dependencies. Install with:")
        print(f"   pip install {' '.join(missing)}")
        return False
    
    return True


def start_server():
    """Start the FastAPI server"""
    print("\n" + "="*70)
    print("STARTING MHPP API SERVER")
    print("="*70)
    print("\nAPI will be available at: http://localhost:8000")
    print("Swagger UI: http://localhost:8000/docs")
    print("ReDoc: http://localhost:8000/redoc")
    print("\nPress CTRL+C to stop the server\n")
    print("="*70 + "\n")
    
    # Start uvicorn
    os.system("uvicorn services.api.app.main:app --reload --port 8000")


if __name__ == "__main__":
    if check_environment():
        start_server()
    else:
        print("\n❌ Environment check failed. Please install dependencies first.")
        sys.exit(1)
