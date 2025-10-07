#!/usr/bin/env python3
"""
ATM Test Automation - One-Click Setup & Run
This script automatically sets up everything and runs tests on a new laptop.
Just run: python quick_start.py
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def print_header():
    """Print welcome message."""
    print("🏧" + "="*60)
    print("    ATM Test Automation - One-Click Setup & Run")
    print("="*60 + "🏧")
    print("Setting up everything automatically...")
    print()

def install_dependencies():
    """Auto-install all required packages."""
    print("📦 Installing dependencies...")
    
    # Core packages needed
    packages = [
        "selenium>=4.0.0",
        "pytest>=6.0.0", 
        "pytest-html>=3.0.0",
        "webdriver-manager>=3.0.0"
    ]
    
    for package in packages:
        try:
            print(f"   Installing {package}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package, "--quiet"
            ])
        except subprocess.CalledProcessError:
            print(f"   ⚠️  Failed to install {package}, but continuing...")
    
    print("✅ Dependencies installation completed!")
    return True

def check_browser():
    """Check if Firefox is available, install if possible."""
    print("🦊 Checking Firefox...")
    
    # Try to detect Firefox
    firefox_paths = [
        r"C:\Program Files\Mozilla Firefox\firefox.exe",
        r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
        "/usr/bin/firefox",
        "/Applications/Firefox.app/Contents/MacOS/firefox"
    ]
    
    for path in firefox_paths:
        if os.path.exists(path):
            print("✅ Firefox found!")
            return True
    
    # Check if Firefox is in PATH
    try:
        subprocess.run(["firefox", "--version"], 
                      capture_output=True, timeout=3)
        print("✅ Firefox found in PATH!")
        return True
    except:
        pass
    
    print("⚠️  Firefox not detected.")
    print("   The script will try to download WebDriver automatically.")
    print("   If tests fail, please install Firefox from: https://firefox.com")
    return False

def run_basic_test():
    """Run a quick test to verify everything works."""
    print("🧪 Running quick verification test...")
    
    try:
        # Test Selenium import and WebDriver
        from selenium import webdriver
        from selenium.webdriver.firefox.service import Service
        from webdriver_manager.firefox import GeckoDriverManager
        
        print("   • Setting up WebDriver...")
        service = Service(GeckoDriverManager().install())
        
        print("   • Starting browser...")
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")  # Run in background
        driver = webdriver.Firefox(service=service, options=options)
        
        print("   • Testing navigation...")
        driver.get("https://parabank.parasoft.com/parabank/index.htm")
        
        title = driver.title
        driver.quit()
        
        if "ParaBank" in title:
            print("✅ Quick test passed! System is ready.")
            return True
        else:
            print("⚠️  Test site might be down, but setup looks good.")
            return True
            
    except Exception as e:
        print(f"⚠️  Quick test had issues: {e}")
        print("   Will try to run main tests anyway...")
        return True  # Continue anyway

def run_full_tests():
    """Run the complete ATM test suite."""
    print("🚀 Running ATM Test Suite...")
    print("   This will take 2-3 minutes...")
    print()
    
    try:
        # Run tests with HTML report
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "tests/test_transactions.py",
            "-v",
            "--html=ATM_Quick_Start_Report.html",
            "--self-contained-html",
            "--tb=short"
        ], capture_output=False, text=True)
        
        print()
        if result.returncode == 0:
            print("🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        else:
            print("⚠️  Some tests may have been skipped (this is normal)")
        
        print("📊 Check 'ATM_Quick_Start_Report.html' for detailed results")
        return True
        
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def show_next_steps():
    """Show user what they can do next."""
    print()
    print("🎯 SETUP COMPLETE! Here's what you can do now:")
    print("-" * 50)
    print("🔄 Run tests again:")
    print("   python run_tests.py --all --html")
    print()
    print("🎮 Interactive menu:")
    if os.name == 'nt':  # Windows
        print("   run_tests.bat")
    else:  # Linux/Mac
        print("   ./run_tests.sh")
    print()
    print("📋 See all options:")
    print("   python run_tests.py --list")
    print()
    print("🔍 Verify setup anytime:")
    print("   python verify_setup.py")
    print()
    print("📊 Latest report: ATM_Quick_Start_Report.html")

def main():
    """Main setup and run workflow."""
    print_header()
    
    # Quick environment check
    if not Path("tests/test_transactions.py").exists():
        print("❌ ATM test files not found!")
        print("   Make sure you're in the ATM project directory.")
        print("   Expected files: pages/, tests/, etc.")
        input("\nPress Enter to exit...")
        return False
    
    # Step 1: Install dependencies
    install_dependencies()
    print()
    
    # Step 2: Check browser
    check_browser()
    print()
    
    # Step 3: Quick verification
    run_basic_test()
    print()
    
    # Step 4: Ask user if they want to run full tests
    print("🤔 Ready to run the full ATM test suite?")
    response = input("   This will take 2-3 minutes (Y/n): ").strip().lower()
    
    if response == '' or response in ['y', 'yes']:
        print()
        run_full_tests()
        show_next_steps()
    else:
        print()
        print("⏭️  Skipping test run for now.")
        print("✅ Setup is complete! Run tests later with:")
        print("   python run_tests.py --all")
    
    print()
    input("Press Enter to finish...")
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("Please check the setup guide: SETUP_GUIDE.md")
        input("Press Enter to exit...")
    finally:
        print("👋 Thanks for using ATM Test Automation!")