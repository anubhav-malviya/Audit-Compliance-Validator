"""
Setup and run script for the Compliance Validator
This script handles environment setup and launches the demo
"""
import subprocess
import sys
from pathlib import Path
import os

def print_banner():
    print("\n" + "="*80)
    print("  AI-POWERED FINANCIAL DOCUMENT COMPLIANCE VALIDATOR - SETUP".center(80))
    print("="*80 + "\n")

def check_python():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python 3.9+ required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def setup_environment():
    """Setup virtual environment"""
    print("\n📦 Setting up Python environment...")
    
    # Check if venv exists
    venv_path = Path("venv")
    if not venv_path.exists():
        print("  Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("  ✅ Virtual environment created")
    else:
        print("  ✅ Virtual environment already exists")
    
    return venv_path

def install_dependencies():
    """Install project dependencies"""
    print("\n📚 Installing dependencies...")
    
    # Get pip path
    if sys.platform == "win32":
        pip_path = Path("venv/Scripts/pip")
    else:
        pip_path = Path("venv/bin/pip")
    
    # Install requirements
    subprocess.run([str(pip_path), "install", "-r", "requirements.txt"], check=True)
    print("  ✅ Dependencies installed")

def setup_config():
    """Setup configuration"""
    print("\n⚙️  Setting up configuration...")
    
    env_file = Path(".env")
    example_file = Path(".env.example")
    
    if not env_file.exists() and example_file.exists():
        print("  Creating .env from .env.example...")
        with open(example_file) as src:
            with open(env_file, 'w') as dst:
                dst.write(src.read())
        print("  ⚠️  Please update .env with your API keys")
    
    print("  ✅ Configuration ready")

def setup_directories():
    """Ensure required directories exist"""
    print("\n📁 Setting up directories...")
    
    dirs = [
        "data/rules",
        "data/samples",
        "reports"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {dir_path}/")

def run_demo():
    """Run the demo"""
    print("\n🚀 Running demonstration...\n")
    
    if sys.platform == "win32":
        python_path = Path("venv/Scripts/python")
    else:
        python_path = Path("venv/bin/python")
    
    subprocess.run([str(python_path), "demo.py"], check=False)

def print_next_steps():
    """Print next steps"""
    print("\n" + "="*80)
    print("  SETUP COMPLETE!".center(80))
    print("="*80 + "\n")
    
    print("📊 NEXT STEPS:\n")
    print("1. Start the API server:")
    if sys.platform == "win32":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("   python -m uvicorn src.api.server:app --reload\n")
    
    print("2. Open API documentation:")
    print("   http://localhost:8000/api/docs\n")
    
    print("3. Run demo again:")
    if sys.platform == "win32":
        print("   venv\\Scripts\\python demo.py")
    else:
        print("   venv/bin/python demo.py\n")
    
    print("4. Validate your own documents:")
    print("   Place PDF/TXT files in data/samples/")
    print("   Update demo.py with new file path\n")
    
    print("📖 For detailed documentation, see README.md\n")

def main():
    print_banner()
    
    # Check Python
    if not check_python():
        return 1
    
    # Setup steps
    try:
        setup_directories()
        setup_environment()
        install_dependencies()
        setup_config()
        print_next_steps()
        
        # Ask to run demo
        print("\n❓ Would you like to run the demo now? (y/n)")
        response = input("  > ").strip().lower()
        
        if response == 'y':
            run_demo()
        
        return 0
    
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
