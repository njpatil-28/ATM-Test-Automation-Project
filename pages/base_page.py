from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class BasePage:
    """Base class to initialize the driver and common methods."""
    
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10) # Set a 10-second explicit wait

    def find_element(self, locator):
        """Waits for and finds a single web element."""
        return self.wait.until(EC.presence_of_element_located(locator))

    def click(self, locator):
        """Waits for and clicks a web element."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        """Waits for an element, clears it, and types text."""
        element = self.wait.until(EC.presence_of_element_located(locator))
        element.clear()
        element.send_keys(text)
        
    def get_text(self, locator):
        """Waits for an element and returns its visible text."""
        return self.wait.until(EC.presence_of_element_located(locator)).text

    def is_element_displayed(self, locator):
        """Checks if an element is present and visible."""
        try:
            return self.find_element(locator).is_displayed()
        except:
            return False