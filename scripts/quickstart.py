#!/usr/bin/env python
"""
Quick start script for Dark Web Intelligence System
"""

import subprocess
import sys
import os
from pathlib import Path
import time

def print_header(text):
    """Print formatted header"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def run_command(cmd, description):
    """Run command and handle errors"""
    print(f"▶ {description}...")
    try:
        subprocess.run(cmd, check=True, shell=True)
        print(f"✓ {description} completed\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}\n")
        return False

def check_file_exists(filepath, create=False):
    """Check if file exists, optionally create it"""
    path = Path(filepath)
    if not path.exists():
        if create:
            path.parent.mkdir(parents=True, exist_ok=True)
            if filepath.endswith('.py'):
                path.write_text('# Placeholder\n')
            else:
                path.touch()
        return False
    return True

def main():
    print_header("Dark Web Intelligence & Monitoring System - Quick Start")
    
    # Check for .env file
    if not check_file_exists('.env'):
        print("⚠ .env file not found. Copying from .env.example...")
        if check_file_exists('.env.example'):
            subprocess.run('copy .env.example .env', shell=True)
            print("✓ Created .env file. Please edit it with your configuration.\n")
        else:
            print("✗ .env.example not found. Please create .env manually.\n")
            return False
    
    # Create necessary directories
    print("▶ Creating directories...")
    dirs = ['logs', 'models', 'screenshots', 'html_archives', 'data']
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
    print("✓ Directories created\n")
    
    # Check Python version
    print(f"▶ Python version: {sys.version}")
    if sys.version_info < (3, 10):
        print("⚠ Python 3.10+ recommended\n")
    else:
        print("✓ Python version OK\n")
    
    # Install requirements
    print_header("Step 1: Installing Dependencies")
    if not run_command(
        f'{sys.executable} -m pip install -r requirements.txt',
        "Installing Python packages"
    ):
        print("⚠ Some packages may have failed to install. Check errors above.\n")
    
    # Initialize database
    print_header("Step 2: Database Setup")
    print("Note: Ensure PostgreSQL is running and configured in .env\n")
    if run_command(
        f'{sys.executable} scripts/init_db.py',
        "Initializing database"
    ):
        print("✓ Database initialized with admin user:")
        print("  Username: admin")
        print("  Password: Admin@123456")
        print("  ⚠ CHANGE THIS PASSWORD IMMEDIATELY IN PRODUCTION!\n")
    
    # Download NLP models
    print_header("Step 3: NLP Models Setup")
    print("This may take several minutes...")
    if run_command(
        f'{sys.executable} scripts/download_models.py',
        "Downloading NLP models"
    ):
        print("✓ NLP models downloaded\n")
    
    # Check Tor
    print_header("Step 4: Services Check")
    print("▶ Checking Tor service...")
    print("  Make sure Tor is running on port 9050 (SOCKS) and 9051 (Control)")
    print("  See README.md for Tor configuration instructions.\n")
    
    print("▶ Checking Redis...")
    print("  Make sure Redis is running on port 6379")
    print("  See README.md for Redis setup.\n")
    
    print("▶ Checking PostgreSQL...")
    print("  Make sure PostgreSQL is configured in .env")
    print("  Default: postgresql://darkweb_user:secure_password@localhost:5432/darkweb_intel\n")
    
    # Start instructions
    print_header("Next Steps")
    print("1. Start services (if using Docker):")
    print("   docker-compose up -d\n")
    
    print("2. Or start manually:")
    print("   a) Start FastAPI backend:")
    print(f"      {sys.executable} -m uvicorn backend.main:app --reload\n")
    
    print("   b) Start Celery worker (in another terminal):")
    print("      celery -A backend.crawler.tasks worker --loglevel=info\n")
    
    print("   c) Start Celery beat scheduler (in another terminal):")
    print("      celery -A backend.crawler.tasks beat --loglevel=info\n")
    
    print("3. Access the API:")
    print("   http://localhost:8000/docs\n")
    
    print("4. Monitor with Flower:")
    print("   http://localhost:5555\n")
    
    print_header("Documentation")
    print("📖 Full documentation: README.md")
    print("🔧 Configuration: .env")
    print("🔐 Security: Check LEGAL_NOTICE.md\n")
    
    print_header("Setup Complete!")
    print("The system is ready to use. Happy hunting! 🎯\n")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠ Setup interrupted by user.\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Setup failed with error: {e}\n")
        sys.exit(1)
