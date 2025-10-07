#!/usr/bin/env python3
"""
ATM Test Runner Script
Provides various options for running ATM automation tests.
"""

import argparse
import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path

def run_command(command, description):
    """Run a shell command and return the result."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully!")
            return True, result.stdout
        else:
            print(f"❌ {description} failed!")
            print(f"Error: {result.stderr}")
            return False, result.stderr
    except Exception as e:
        print(f"❌ Exception during {description}: {e}")
        return False, str(e)

def generate_report_name():
    """Generate a timestamped report name."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"ATM_Test_Report_{timestamp}.html"

def run_all_tests(args):
    """Run all ATM test cases."""
    report_name = generate_report_name() if args.timestamp else "ATM_Test_Report.html"
    
    command = [
        "python", "-m", "pytest",
        "tests/test_transactions.py",
        "-v"
    ]
    
    if args.html:
        command.extend(["--html", report_name, "--self-contained-html"])
    
    if args.capture == "no":
        command.append("-s")
    
    success, output = run_command(" ".join(command), "Running all ATM tests")
    
    if args.html and success:
        print(f"📊 HTML report generated: {report_name}")
    
    return success

def run_specific_test(test_name, args):
    """Run a specific test case."""
    report_name = generate_report_name() if args.timestamp else f"ATM_Test_{test_name}.html"
    
    command = [
        "python", "-m", "pytest",
        f"tests/test_transactions.py::{test_name}",
        "-v", "-s"
    ]
    
    if args.html:
        command.extend(["--html", report_name, "--self-contained-html"])
    
    success, output = run_command(" ".join(command), f"Running test: {test_name}")
    
    if args.html and success:
        print(f"📊 HTML report generated: {report_name}")
    
    return success

def run_smoke_tests(args):
    """Run only critical smoke tests."""
    tests = [
        "test_tc_atm_001_positive_login",
        "test_tc_atm_003_valid_withdrawal"
    ]
    
    for test in tests:
        print(f"\n{'='*50}")
        success = run_specific_test(test, args)
        if not success:
            print(f"❌ Smoke test failed: {test}")
            return False
    
    print("\n✅ All smoke tests passed!")
    return True

def list_available_tests():
    """List all available test cases."""
    print("📋 Available ATM Test Cases:")
    print("-" * 50)
    print("🔐 Login Tests:")
    print("  • test_tc_atm_001_positive_login    - Valid PIN entry")
    print("  • test_tc_atm_002_negative_login    - Invalid PIN entry")
    print()
    print("💰 Transaction Tests:")
    print("  • test_tc_atm_003_valid_withdrawal  - Successful cash withdrawal")
    print("  • test_tc_atm_004_insufficient_funds - Insufficient funds error")
    print()
    print("🔍 Utility Tests:")
    print("  • test_balance_retrieval_comparison - Balance verification methods")
    print()
    print("📊 Test Suites:")
    print("  • --all         - Run all tests")
    print("  • --smoke       - Run critical tests only")
    print("  • --login       - Run login tests only")
    print("  • --transaction - Run transaction tests only")

def run_test_suite(suite_type, args):
    """Run a specific test suite."""
    if suite_type == "login":
        tests = ["test_tc_atm_001_positive_login", "test_tc_atm_002_negative_login"]
    elif suite_type == "transaction":
        tests = ["test_tc_atm_003_valid_withdrawal", "test_tc_atm_004_insufficient_funds"]
    else:
        print(f"❌ Unknown test suite: {suite_type}")
        return False
    
    for test in tests:
        print(f"\n{'='*50}")
        success = run_specific_test(test, args)
        if not success and args.fail_fast:
            print(f"❌ Test suite stopped due to failure: {test}")
            return False
    
    print(f"\n✅ Test suite '{suite_type}' completed!")
    return True

def setup_environment():
    """Check and setup the test environment."""
    print("🔧 Checking test environment...")
    
    # Check if we're in the right directory
    if not Path("tests/test_transactions.py").exists():
        print("❌ Test files not found. Please run from the ATM project directory.")
        return False
    
    # Check if dependencies are installed
    try:
        import selenium
        import pytest
        print("✅ Required dependencies found")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("   Run: pip install -r requirements-minimal.txt")
        return False
    
    return True

def main():
    """Main test runner function."""
    parser = argparse.ArgumentParser(
        description="ATM Test Automation Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_tests.py --all                    # Run all tests
  python run_tests.py --smoke                  # Run smoke tests
  python run_tests.py --test test_tc_atm_001_positive_login
  python run_tests.py --login --html           # Run login tests with HTML report
  python run_tests.py --list                   # List available tests
        """
    )
    
    # Test selection
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Run all ATM tests")
    group.add_argument("--smoke", action="store_true", help="Run critical smoke tests")
    group.add_argument("--login", action="store_true", help="Run login tests only")
    group.add_argument("--transaction", action="store_true", help="Run transaction tests only")
    group.add_argument("--test", help="Run specific test by name")
    group.add_argument("--list", action="store_true", help="List available tests")
    
    # Report options
    parser.add_argument("--html", action="store_true", help="Generate HTML report")
    parser.add_argument("--timestamp", action="store_true", help="Add timestamp to report name")
    
    # Execution options
    parser.add_argument("--capture", choices=["sys", "no"], default="sys",
                       help="Capture output (sys=capture, no=show live)")
    parser.add_argument("--fail-fast", action="store_true", 
                       help="Stop on first failure")
    
    args = parser.parse_args()
    
    print("🏧 ATM Test Automation Runner")
    print("=" * 50)
    
    # List tests if requested
    if args.list:
        list_available_tests()
        return
    
    # Setup environment
    if not setup_environment():
        sys.exit(1)
    
    # Run tests based on arguments
    success = False
    
    if args.all:
        success = run_all_tests(args)
    elif args.smoke:
        success = run_smoke_tests(args)
    elif args.login:
        success = run_test_suite("login", args)
    elif args.transaction:
        success = run_test_suite("transaction", args)
    elif args.test:
        success = run_specific_test(args.test, args)
    
    # Exit with appropriate code
    if success:
        print("\n🎉 Test execution completed successfully!")
        sys.exit(0)
    else:
        print("\n❌ Test execution failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()