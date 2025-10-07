#!/usr/bin/env python3
"""
ATM Test Automation - Complete Setup & Run Script
This script automatically sets up everything and runs the full test suite.
Perfect for new laptop setup - just run: python setup.py
"""

import subprocess
import sys
import os
from pathlib import Path

def install_dependencies():
    """Install required Python packages."""
    print("📦 Installing dependencies...")
    try:
        # First try with requirements-minimal.txt
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements-minimal.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("⚠️  requirements-minimal.txt not found, installing core packages...")
        # Fallback: install essential packages directly
        core_packages = ["selenium>=4.0.0", "pytest>=6.0.0", "pytest-html", "webdriver-manager"]
        try:
            for package in core_packages:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print("✅ Core dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False

def check_firefox():
    """Check if Firefox is available."""
    print("🦊 Checking Firefox installation...")
    try:
        # Try to find Firefox executable
        firefox_paths = [
            r"C:\Program Files\Mozilla Firefox\firefox.exe",
            r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
            "/usr/bin/firefox",
            "/Applications/Firefox.app/Contents/MacOS/firefox"
        ]
        
        for path in firefox_paths:
            if os.path.exists(path):
                print(f"✅ Firefox found at: {path}")
                return True
        
        print("⚠️  Firefox not found in common locations.")
        print("   Please ensure Firefox is installed for Selenium tests.")
        return False
    except Exception as e:
        print(f"❌ Error checking Firefox: {e}")
        return False

def run_basic_test():
    """Run a quick browser test to validate setup."""
    print("🧪 Running basic browser test...")
    try:
        subprocess.check_call([sys.executable, "atm_automation.py"])
        print("✅ Basic browser test completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Basic test failed: {e}")
        return False

def run_full_tests():
    """Run all ATM test cases."""
    print("🚀 Running full ATM test suite...")
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/test_transactions.py", 
            "-v", 
            "--html=ATM_Test_Report_Latest.html", 
            "--self-contained-html"
        ], capture_output=True, text=True)
        
        print("📊 Test Results:")
        print(result.stdout)
        if result.stderr:
            print("Errors/Warnings:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("✅ All tests completed successfully!")
            print("📋 Check 'ATM_Test_Report_Latest.html' for detailed results.")
        else:
            print("⚠️  Some tests may have failed or been skipped.")
            print("📋 Check the HTML report for details.")
        
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Failed to run tests: {e}")
        return False

def main():
    """Main automated setup and test execution workflow."""
    print("🏧 ATM Test Automation - Complete Setup & Run")
    print("=" * 60)
    print("🚀 Automated setup for new laptop - everything will run automatically!")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not Path("pages").exists() or not Path("tests").exists():
        print("❌ Please run this script from the ATM project root directory.")
        print("   Expected structure: pages/, tests/, atm_automation.py")
        sys.exit(1)
    
    print("📁 Project structure verified ✅")
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed. Please install dependencies manually.")
        sys.exit(1)
    
    # Check Firefox
    firefox_ok = check_firefox()
    
    # Run basic test
    if firefox_ok:
        basic_test_ok = run_basic_test()
        if not basic_test_ok:
            print("⚠️  Basic test failed. Check your browser setup.")
    
    
    test_success = run_full_tests()
    
    print("\n" + "=" * 50)
    print("🎉 AUTOMATED SETUP COMPLETE!")
    print("=" * 50)
    
    if test_success:
        print("📊 Your ATM test automation is ready to use!")
    else:
        print("⚠️  Setup completed with some test issues")
    
    print("\n🔄 To run tests again anytime:")
    print("   • python run_tests.py --all")
    print("   • python -m pytest tests/test_transactions.py -v")
    print("\n📋 Generated report: ATM_Test_Report_Latest.html")
if __name__ == "__main__":
    main()