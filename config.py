"""
ATM Test Automation Configuration File
Contains all configurable parameters for the testing framework.
"""

# ============================================================================
# TEST ENVIRONMENT CONFIGURATION
# ============================================================================

# Base URL for the ATM application (ParaBank demo site)
BASE_URL = "https://parabank.parasoft.com/parabank/index.htm"

# Alternative URLs for different test environments
URLS = {
    "production": "https://parabank.parasoft.com/parabank/index.htm",
    "staging": "https://parabank.parasoft.com/parabank/index.htm",
    "local": "http://localhost:8080/parabank"  # If running locally
}

# ============================================================================
# TEST DATA CONFIGURATION
# ============================================================================

# Valid test account credentials
VALID_CREDENTIALS = {
    "username": "abc",
    "password": "abc123"
}

# Invalid credentials for negative testing
INVALID_CREDENTIALS = {
    "username": "abc",
    "password": "wrongpassword123"
}

# Alternative test accounts (if you have multiple)
TEST_ACCOUNTS = [
    {"username": "john", "password": "demo"},
    {"username": "admin", "password": "admin"},
]

# ============================================================================
# TRANSACTION CONFIGURATION
# ============================================================================

# ATM transaction amounts
WITHDRAWAL_AMOUNTS = {
    "small": 50.00,
    "medium": 100.00,
    "large": 500.00,
    "excess": 50000.00  # For insufficient funds testing
}

# Minimum balance required to safely run withdrawal tests
MIN_BALANCE_REQUIRED = 200.00

# Maximum number of retry attempts for flaky operations
MAX_RETRY_ATTEMPTS = 3

# ============================================================================
# BROWSER CONFIGURATION
# ============================================================================

# Default browser for testing
DEFAULT_BROWSER = "firefox"

# Browser options
BROWSER_OPTIONS = {
    "firefox": {
        "headless": False,
        "window_size": "1920,1080",
        "disable_gpu": True
    },
    "chrome": {
        "headless": False,
        "window_size": "1920,1080",
        "disable_gpu": True,
        "no_sandbox": True
    }
}

# WebDriver wait timeouts (in seconds)
TIMEOUTS = {
    "implicit_wait": 10,
    "explicit_wait": 10,
    "page_load": 30,
    "script_timeout": 30
}

# ============================================================================
# TEST EXECUTION CONFIGURATION
# ============================================================================

# Test execution settings
TEST_CONFIG = {
    "capture_screenshots": True,
    "screenshot_on_failure": True,
    "save_page_source": True,
    "retry_failed_tests": True,
    "parallel_execution": False,
    "max_workers": 4
}

# Report configuration
REPORT_CONFIG = {
    "html_report": True,
    "xml_report": False,
    "json_report": False,
    "report_title": "ATM Test Automation Report",
    "report_description": "Comprehensive testing of ATM banking operations"
}

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_path": "logs/atm_tests.log",
    "console_output": True
}

# ============================================================================
# ATM-SPECIFIC CONFIGURATION
# ============================================================================

# ATM operation timeouts (simulating real ATM timing)
ATM_TIMEOUTS = {
    "card_insert": 2,      # Time to "insert card"
    "pin_entry": 1,        # Time between PIN digits
    "menu_selection": 1,   # Time to select menu options
    "transaction_process": 3,  # Time to process transaction
    "cash_dispense": 2,    # Time to "dispense cash"
    "receipt_print": 1     # Time to "print receipt"
}

# ATM business rules
ATM_RULES = {
    "max_withdrawal_amount": 1000.00,
    "min_withdrawal_amount": 10.00,
    "daily_withdrawal_limit": 2000.00,
    "max_pin_attempts": 3,
    "session_timeout": 300  # 5 minutes
}

# ============================================================================
# ERROR MESSAGES (for validation)
# ============================================================================

EXPECTED_MESSAGES = {
    "login_error": "The username and password could not be verified.",
    "insufficient_funds": "You must have sufficient funds",
    "transfer_complete": "Transfer Complete",
    "invalid_amount": "Please enter a valid amount",
    "session_timeout": "Your session has timed out"
}

# ============================================================================
# TEST ENVIRONMENT DETECTION
# ============================================================================

import os

def get_environment():
    """Detect current test environment."""
    return os.getenv("TEST_ENV", "production").lower()

def get_base_url():
    """Get base URL based on current environment."""
    env = get_environment()
    return URLS.get(env, URLS["production"])

def is_headless_mode():
    """Check if tests should run in headless mode."""
    return os.getenv("HEADLESS", "false").lower() == "true"

def get_browser():
    """Get browser to use for testing."""
    return os.getenv("BROWSER", DEFAULT_BROWSER).lower()