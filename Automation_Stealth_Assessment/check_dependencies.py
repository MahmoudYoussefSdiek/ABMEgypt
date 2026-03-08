"""
Dependency checker for Turnstile automation tests.
Run this first to ensure everything is set up correctly.
"""

import sys
import subprocess


def check_python_version():
    """Check if Python version is 3.9+"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Need 3.9+")
        return False


def check_playwright():
    """Check if Playwright is installed"""
    try:
        import playwright
        print(f"✅ Playwright installed (version: {playwright.__version__})")
        return True
    except ImportError:
        print("❌ Playwright not installed")
        print("   Install with: pip install playwright")
        return False


def check_browser_drivers():
    """Check if Chromium browser is installed"""
    try:
        result = subprocess.run(
            ["playwright", "install", "--dry-run", "chromium"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if "chromium" in result.stdout.lower() or result.returncode == 0:
            print("✅ Chromium browser installed")
            return True
        else:
            print("❌ Chromium browser not installed")
            print("   Install with: playwright install chromium")
            return False
    except FileNotFoundError:
        print("⚠️  Could not verify browser installation")
        print("   If tests fail, run: playwright install chromium")
        return True  # Don't block, let user try
    except Exception as e:
        print(f"⚠️  Could not verify browser: {str(e)}")
        return True  # Don't block


def main():
    print("\n" + "="*60)
    print(" TURNSTILE AUTOMATION - DEPENDENCY CHECK")
    print("="*60 + "\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Playwright Library", check_playwright),
        ("Browser Drivers", check_browser_drivers),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"Checking {name}...")
        results.append(check_func())
        print()
    
    print("="*60)
    if all(results):
        print("✅ All dependencies OK - Ready to run tests!")
        print("\nQuick start:")
        print("  python turnstile_simple_test.py")
        print("  python turnstile_automation_test.py")
    else:
        print("❌ Some dependencies missing - See messages above")
        print("\nInstallation commands:")
        print("  pip install playwright")
        print("  playwright install chromium")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
