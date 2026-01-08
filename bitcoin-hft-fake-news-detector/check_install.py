# check_install.py
import subprocess
import sys

def check_packages():
    required = {
        'requests': 'requests',
        'pandas': 'pandas',
        'nltk': 'nltk',
        'textblob': 'textblob',
        'sklearn': 'scikit-learn'
    }
    
    print("🔍 Checking required packages...")
    missing = []
    
    for import_name, package_name in required.items():
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name}")
            missing.append(package_name)
    
    if missing:
        print(f"\n📦 Installing missing packages...")
        for package in missing:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    
    # Download NLTK data
    try:
        import nltk
        nltk.download('vader_lexicon', quiet=True)
        print("\n✅ NLTK data downloaded")
    except:
        print("\n⚠️  Could not download NLTK data")

if __name__ == "__main__":
    check_packages()