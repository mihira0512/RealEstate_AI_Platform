"""
Makefile-like commands for development
Run: python -m scripts.makefile <command>
"""

def help():
    """Show available commands"""
    print("""
MHPP-Upgrade Development Commands:

  setup           - Setup development environment
  test            - Run tests
  lint            - Lint code
  format          - Format code
  type-check      - Type check with mypy
  migrate         - Run database migrations
  seed            - Seed database with sample data
  serve           - Start all services
  serve-api       - Start API only
  serve-web       - Start web only
  clean           - Clean build artifacts
  docker-build    - Build Docker images
  docker-up       - Start Docker containers
  docker-down     - Stop Docker containers
  """)


def setup():
    """Setup development environment"""
    import subprocess
    print("Setting up development environment...")
    subprocess.run(["pip", "install", "-r", "services/api/requirements.txt"])
    subprocess.run(["npm", "install"], cwd="web/app")
    print("Setup complete!")


def test():
    """Run tests"""
    import subprocess
    print("Running tests...")
    subprocess.run(["pytest", "services/api/tests", "-v"])


def lint():
    """Lint code"""
    import subprocess
    print("Linting code...")
    subprocess.run(["flake8", "services/api/app", "--max-line-length=120"])


def format_code():
    """Format code"""
    import subprocess
    print("Formatting code...")
    subprocess.run(["black", "services/"])
    subprocess.run(["isort", "services/"])


def type_check():
    """Type check"""
    import subprocess
    print("Type checking...")
    subprocess.run(["mypy", "services/api/app", "--ignore-missing-imports"])


def migrate():
    """Run database migrations"""
    import subprocess
    print("Running migrations...")
    # TODO: Implement migration


def seed():
    """Seed database"""
    import subprocess
    print("Seeding database...")
    subprocess.run(["python", "scripts/seed_db.py"])


def serve():
    """Start all services"""
    import subprocess
    print("Starting all services...")
    subprocess.run(["docker-compose", "up"])


def serve_api():
    """Start API only"""
    import subprocess
    print("Starting API...")
    subprocess.run(["docker-compose", "up", "api"])


def serve_web():
    """Start web only"""
    import subprocess
    print("Starting web...")
    subprocess.run(["docker-compose", "up", "web"])


def clean():
    """Clean build artifacts"""
    import shutil
    import os
    print("Cleaning...")
    for root, dirs, files in os.walk("."):
        for dir in dirs:
            if dir == "__pycache__":
                shutil.rmtree(os.path.join(root, dir))
            if dir == ".pytest_cache":
                shutil.rmtree(os.path.join(root, dir))
            if dir == ".mypy_cache":
                shutil.rmtree(os.path.join(root, dir))
            if dir == "node_modules":
                shutil.rmtree(os.path.join(root, dir))


def docker_build():
    """Build Docker images"""
    import subprocess
    print("Building Docker images...")
    subprocess.run(["docker-compose", "build"])


def docker_up():
    """Start Docker containers"""
    import subprocess
    print("Starting Docker containers...")
    subprocess.run(["docker-compose", "up", "-d"])


def docker_down():
    """Stop Docker containers"""
    import subprocess
    print("Stopping Docker containers...")
    subprocess.run(["docker-compose", "down"])


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        help()
        sys.exit(0)
    
    command = sys.argv[1]
    
    if command == "setup":
        setup()
    elif command == "test":
        test()
    elif command == "lint":
        lint()
    elif command == "format":
        format_code()
    elif command == "type-check":
        type_check()
    elif command == "migrate":
        migrate()
    elif command == "seed":
        seed()
    elif command == "serve":
        serve()
    elif command == "serve-api":
        serve_api()
    elif command == "serve-web":
        serve_web()
    elif command == "clean":
        clean()
    elif command == "docker-build":
        docker_build()
    elif command == "docker-up":
        docker_up()
    elif command == "docker-down":
        docker_down()
    else:
        help()
