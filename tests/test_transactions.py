import pytest
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select 
from webdriver_manager.firefox import GeckoDriverManager
from pages.login_page import LoginPage
from pages.transaction_page import TransactionPage 
import time
from selenium.common.exceptions import NoSuchElementException

# --- TEST DATA ---
VALID_USER = "abc"
VALID_PASS = "abc123"
BASE_URL = "https://parabank.parasoft.com/parabank/index.htm"
INVALID_PASS = "wrongpassword123"
WITHDRAWAL_AMOUNT = 100.00
EXCESS_AMOUNT = 50000.00 
MIN_BALANCE_REQUIRED = 200.00 # Minimum balance needed to run a $100 withdrawal

# --- FIXTURE (Changed to 'function' scope for better isolation) ---
@pytest.fixture(scope="function") 
def driver_setup(request):
    """Sets up and tears down the WebDriver for each function."""
    service = Service(r"C:\Users\Lenovo\.wdm\drivers\geckodriver\win64\v0.36.0\geckodriver.exe")
    driver = webdriver.Firefox(service=service)
    driver.get(BASE_URL)
    driver.maximize_window()
    yield driver
    # Teardown: Close the browser after each test function
    driver.quit()

# --- UTILITY FUNCTIONS ---

def logout_and_cleanup(driver):
    """Safely logs out the user."""
    try:
        driver.find_element(By.LINK_TEXT, "Log Out").click()
        time.sleep(1)
    except:
        driver.get(BASE_URL)
        time.sleep(1)

def create_second_account(driver):
    """Opens a new Savings account if one doesn't exist."""
    try:
        driver.find_element(By.LINK_TEXT, "Open New Account").click()
        time.sleep(1)
        Select(driver.find_element(By.ID, "type")).select_by_index(1) 
        Select(driver.find_element(By.ID, "fromAccountId")).select_by_index(0) 
        driver.find_element(By.XPATH, "//input[@value='Open New Account']").click()
        time.sleep(2)
        print("✅ Second Savings account created successfully!")
        return True
    except Exception:
        return False

def login_and_setup(driver, username, password):
    """Logs in and ensures the user has two accounts for transfer tests."""
    logout_and_cleanup(driver) # Start clean
    driver.get(BASE_URL)
    time.sleep(2)
    login_page = LoginPage(driver)
    
    # 1. Login
    login_page.login_to_account(username, password)
    time.sleep(2)
    assert login_page.is_login_successful() == True, "Precondition: Failed to log in."
    
    # 2. Account Check & Setup (Ensure 2 accounts exist for transfer)
    try:
        driver.find_element(By.LINK_TEXT, "Transfer Funds").click()
        time.sleep(1)
        num_accounts = len(Select(driver.find_element(By.ID, "fromAccountId")).options)
        
        if num_accounts < 2:
            print("🔍 Only one account detected. Creating second account...")
            driver.find_element(By.LINK_TEXT, "Accounts Overview").click() # Navigate away from Transfer
            create_second_account(driver)
            driver.find_element(By.LINK_TEXT, "Accounts Overview").click() # Return to Overview
        else:
            print(f"✅ {num_accounts} accounts detected. Ready for transfer tests.")
        
        driver.find_element(By.LINK_TEXT, "Accounts Overview").click() 
        time.sleep(2)
    except Exception as e:
        print(f"Account check utility error: {e}")

def get_current_balance(driver, account_index=0):
    """Navigates to the overview and gets the balance for the specified account index."""
    try:
        driver.find_element(By.LINK_TEXT, "Accounts Overview").click() 
        time.sleep(2) 
        balance_locator = (By.XPATH, f"//table[@id='accountTable']/tbody/tr[{account_index + 1}]/td[2]")
        balance_text = driver.find_element(*balance_locator).text
        return float(balance_text.replace('$', '').replace(',', ''))
    except Exception:
        return None

# =========================================================================
# 1. LOGIN TESTS (ATM Access)
# =========================================================================

def test_tc_atm_001_positive_login(driver_setup):
    """Tests TC-ATM-001: Successful login (ATM Card Insert/PIN Entry)."""
    driver = driver_setup
    login_and_setup(driver, VALID_USER, VALID_PASS)
    login_page = LoginPage(driver)
    
    assert login_page.is_login_successful() == True, "TC-ATM-001 Failed: Login was unsuccessful."
    
    logout_and_cleanup(driver)


def test_tc_atm_002_negative_login(driver_setup):
    """Tests TC-ATM-002: Login failure using wrong PIN/Password."""
    driver = driver_setup
    logout_and_cleanup(driver) 
    driver.get(BASE_URL) 
    time.sleep(1)
    login_page = LoginPage(driver)
    
    login_page.login_to_account(VALID_USER, INVALID_PASS)
    time.sleep(1)
    
    expected_error = "The username and password could not be verified."
    actual_error = login_page.get_error_message()
    
    assert expected_error in actual_error, f"TC-ATM-002 Failed: Expected '{expected_error}', but got '{actual_error}'"


# =========================================================================
# 2. TRANSACTION TESTS (ATM Withdrawal Logic)
# =========================================================================

def test_tc_atm_003_valid_withdrawal(driver_setup):
    """Tests TC-ATM-003: Positive Cash Withdrawal (Successful Transfer)."""
    driver = driver_setup
    login_and_setup(driver, VALID_USER, VALID_PASS) # Ensures 2 accounts exist

    # 1. Pre-Check: ONLY run transfer if balance is high enough
    initial_balance = get_current_balance(driver, account_index=0)
    assert initial_balance is not None, "Precondition Failed: Cannot retrieve initial balance."
    
    # Skip test if balance is too low to prevent permanent data corruption
    if initial_balance < MIN_BALANCE_REQUIRED:
        pytest.skip(f"Skipping withdrawal test: Balance (${initial_balance:.2f}) is too low.")
    
    trans_page = TransactionPage(driver)
    
    # 2. Action: Perform Transfer (Withdrawal) 
    trans_page.navigate_to_transfer()
    # Transferring FROM account index 0 TO account index 1
    trans_page.perform_transfer(WITHDRAWAL_AMOUNT, from_account_index=0, to_account_index=1)
    
    # 3. Verification: Check Status Message
    assert "Transfer Complete" in trans_page.get_transfer_status_message(), "TC-ATM-003 Failed: Transfer success message not found."
    
    # 4. Final Check: Verify updated balance (Crucial ATM logic test)
    final_balance = get_current_balance(driver, account_index=0) 
    expected_final_balance = initial_balance - WITHDRAWAL_AMOUNT
    
    # Assert balance is correct and positive (not negative)
    assert abs(final_balance - expected_final_balance) < 0.01, \
        f"TC-ATM-003 Failed: Expected balance {expected_final_balance}, but got {final_balance}"
    assert final_balance >= 0, "TC-ATM-003 Failed: Balance became negative after transfer."
    
    logout_and_cleanup(driver)


def test_tc_atm_004_insufficient_funds(driver_setup):
    """Tests TC-ATM-004: Negative Withdrawal (Insufficient Funds)."""
    driver = driver_setup
    login_and_setup(driver, VALID_USER, VALID_PASS) # Ensures 2 accounts exist
    trans_page = TransactionPage(driver)
    
    initial_balance = get_current_balance(driver, account_index=0)
    assert initial_balance is not None, "Precondition Failed: Cannot retrieve initial balance."
    # Skip test if balance is too low to prevent permanent data corruption

    if initial_balance < EXCESS_AMOUNT:
        pytest.skip(f"Skipping withdrawal test: Balance (${initial_balance:.2f}) is too low.")

    trans_page = TransactionPage(driver)

    # 1. Action: Attempt to Transfer excess amount
    trans_page.navigate_to_transfer()
    # Attempting to transfer from account 0 to account 1
    trans_page.perform_transfer(EXCESS_AMOUNT, from_account_index=0, to_account_index=1)
    
    # 2. Verification: Check for Insufficient Funds Error Message
    actual_message = trans_page.get_transfer_status_message()
    
    # Assert that the system correctly cancels the transaction
    assert "You must have sufficient funds" in actual_message, \
        f"TC-ATM-004 Failed: Expected Insufficient Funds error, but got {actual_message}"
    
    logout_and_cleanup(driver)

def get_balance_from_details_page(driver, account_index=0):
    """
    Clicks on an account link and retrieves the balance from the Account Details page.
    """
    try:
        # Ensure we're on accounts overview page first
        driver.find_element(By.LINK_TEXT, "Accounts Overview").click()
        time.sleep(2)
        
        # Click the link for the specific account
        account_link_locator = (By.XPATH, f"//table[@id='accountTable']/tbody/tr[{account_index + 1}]/td[1]/a")
        
        try:
            account_link = driver.find_element(*account_link_locator)
            account_link.click()
            time.sleep(3)
        except:
            # Fallback: try to find account links by index
            account_links = driver.find_elements(By.XPATH, "//table[@id='accountTable']//a")
            if account_links and account_index < len(account_links):
                account_links[account_index].click()
                time.sleep(3)
            else:
                return None

        # Try multiple locators for the balance (ordered by reliability)
        balance_locators = [
            (By.XPATH, "//td[contains(text(), 'Balance')]/following-sibling::td"),  # Most reliable
            (By.XPATH, "//table[@id='accountDetails']//td[contains(text(), '$')]"),
            (By.XPATH, "//td[contains(text(), '$')]"),  # Broadest search
            (By.XPATH, "//table[@id='accountDetails']//tr[td[text()='Balance:']]/td[2]")  # Original
        ]
        
        for locator in balance_locators:
            try:
                balance_element = driver.find_element(*locator)
                balance_text = balance_element.text
                if '$' in balance_text:  # Validate it's actually a balance
                    return float(balance_text.replace('$', '').replace(',', ''))
            except:
                continue
        
        return None
        
    except Exception as e:
        print(f"❌ Could not retrieve balance from details page: {e}")
        return None


def test_balance_retrieval_comparison(driver_setup):
    """Test to compare balance retrieval methods."""
    driver = driver_setup
    login_and_setup(driver, VALID_USER, VALID_PASS)
    
    print("� Testing balance retrieval methods...")
    
    # Method 1: Get balance from overview table
    overview_balance = get_current_balance(driver, account_index=0)
    print(f"Overview method: ${overview_balance}")
    
    # Method 2: Get balance from details page
    details_balance = get_balance_from_details_page(driver, account_index=0)
    print(f"Details method: ${details_balance}")
    
    # Verify both methods work
    assert overview_balance is not None, "Overview balance method failed"
    assert details_balance is not None, "Details balance method failed"
    
    # They should return the same value
    assert abs(overview_balance - details_balance) < 0.01, \
        f"Balance mismatch: Overview=${overview_balance}, Details=${details_balance}"
    
    print(f"✅ Both methods work and return consistent balance: ${overview_balance}")
    
    logout_and_cleanup(driver)
    
