from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class LoginPage(BasePage):
    """Page object model for the ATM/Banking Login Screen."""
    
    # --- LOCATORS (The "Where" on the page) ---
    USERNAME_FIELD = (By.NAME, "username")
    PASSWORD_FIELD = (By.NAME, "password")
    LOGIN_BUTTON = (By.XPATH, "//input[@value='Log In']")
    
    # After successful login, we verify this element is present on the new page
    ACCOUNT_OVERVIEW_HEADER = (By.XPATH, "//h1[contains(text(),'Accounts Overview')]")
    
    # Error message locator for negative test case
    LOGIN_ERROR_MESSAGE = (By.CLASS_NAME, "error")


    # --- ACTIONS (The "What" to do) ---
    def login_to_account(self, username, password):
        """Performs the full login action."""
        self.type(self.USERNAME_FIELD, username)
        self.type(self.PASSWORD_FIELD, password)
        self.click(self.LOGIN_BUTTON)

    def is_login_successful(self):
        """Checks if the user has landed on the Accounts Overview page."""
        # Use a short timeout check here since the page has already loaded
        return self.is_element_displayed(self.ACCOUNT_OVERVIEW_HEADER)

    def get_error_message(self):
        """Retrieves the error message text."""
        return self.get_text(self.LOGIN_ERROR_MESSAGE)