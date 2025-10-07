from pages.base_page import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select  # <-- REQUIRED IMPORT
import time # Used sparingly for stability on demo sites

class TransactionPage(BasePage):
    """Page object model for Fund Transfer and Balance Verification."""
    
    # --- LOCATORS ---
    TRANSFER_LINK = (By.LINK_TEXT, "Transfer Funds")
    
    # Locators on the Transfer Funds form
    AMOUNT_FIELD = (By.ID, "amount")
    FROM_ACCOUNT_DROPDOWN = (By.ID, "fromAccountId")
    TO_ACCOUNT_DROPDOWN = (By.ID, "toAccountId")
    TRANSFER_BUTTON = (By.XPATH, "//input[@value='Transfer']")
    
    # Locators for results/verification
    TRANSFER_SUCCESS_HEADER = (By.XPATH, "//h1[contains(text(), 'Transfer Complete')]")
    # ParaBank's main error message is often in the same class as login error
    ERROR_MESSAGE = (By.CLASS_NAME, "error") 
    
    
    # --- ACTIONS ---
    def navigate_to_transfer(self):
        """Clicks the Transfer Funds link from the main menu."""
        self.click(self.TRANSFER_LINK)
        # Wait for the transfer form to load before proceeding
        from selenium.webdriver.support import expected_conditions as EC
        import time
        self.wait.until(EC.presence_of_element_located(self.AMOUNT_FIELD))
        time.sleep(2)  # Additional wait for dropdowns to populate 

    def perform_transfer(self, amount, from_account_index=0, to_account_index=1):
        """
        Fills out the transfer form and submits.
        Assumes accounts at the given indices exist.
        """
        # Fill the amount first
        self.type(self.AMOUNT_FIELD, str(amount))
        
        # Wait a bit more for dropdowns to load
        import time
        time.sleep(2)
        
        # Select the 'From' account - use select_by_visible_text or value instead of index
        from_dropdown = Select(self.find_element(self.FROM_ACCOUNT_DROPDOWN))
        from_options = from_dropdown.options
        
        print(f"FROM dropdown has {len(from_options)} options")
        for i, option in enumerate(from_options):
            print(f"  Option {i}: value='{option.get_attribute('value')}' text='{option.text}'")
        
        if len(from_options) > from_account_index:
            # Use the value attribute which is more reliable
            from_value = from_options[from_account_index].get_attribute("value")
            from_dropdown.select_by_value(from_value)
            print(f"Selected FROM account: {from_options[from_account_index].text}")
        else:
            print(f"ERROR: Not enough FROM accounts. Need {from_account_index+1}, but only {len(from_options)} available")
        
        # Select the 'To' account 
        to_dropdown = Select(self.find_element(self.TO_ACCOUNT_DROPDOWN))
        to_options = to_dropdown.options
        
        print(f"TO dropdown has {len(to_options)} options")
        for i, option in enumerate(to_options):
            print(f"  Option {i}: value='{option.get_attribute('value')}' text='{option.text}'")
        
        if len(to_options) > to_account_index:
            # Use the value attribute which is more reliable
            to_value = to_options[to_account_index].get_attribute("value")
            to_dropdown.select_by_value(to_value)
            print(f"Selected TO account: {to_options[to_account_index].text}")
        else:
            print(f"ERROR: Not enough TO accounts. Need {to_account_index+1}, but only {len(to_options)} available")

        # Click transfer regardless to see what happens
        self.click(self.TRANSFER_BUTTON)

    def get_transfer_status_message(self):
        """Gets the success/error message text after transfer attempt."""
        import time
        time.sleep(2)  # Wait for any messages to appear
        
        # Check for success header (high priority)
        try:
            if self.is_element_displayed(self.TRANSFER_SUCCESS_HEADER):
                message = self.get_text(self.TRANSFER_SUCCESS_HEADER)
                print(f"Found success message: '{message}'")
                return message
        except Exception as e:
            print(f"No success header found: {e}")
        
        # Check for general error message (used for Insufficient Funds)
        try:
            error_element = self.find_element(self.ERROR_MESSAGE)
            message = error_element.text
            print(f"Found error message: '{message}'")
            return message
        except Exception as e:
            print(f"No error message found: {e}")
        
        # Check page source for any transfer-related text
        try:
            page_source = self.driver.page_source.lower()
            if 'transfer complete' in page_source:
                return "Transfer Complete (found in page source)"
            elif 'error' in page_source:
                return "Error detected in page source"
            elif 'insufficient' in page_source:
                return "Insufficient funds detected in page source"
        except:
            pass
            
        # If neither success nor main error is found, return generic status
        print("No status message found anywhere")
        return "Status message not found."

    def get_account_balance(self, account_index=0):
        """
        Retrieves the balance for a specific account index from the Account Overview table.
        Used by the test file's utility function.
        """
        # XPath to find the balance (2nd TD) in the row of the specified account index (tr[index+1])
        # This locator is highly stable on the ParaBank site.
        balance_locator = (By.XPATH, f"//table[@id='accountTable']/tbody/tr[{account_index + 1}]/td[2]")
        return self.get_text(balance_locator)