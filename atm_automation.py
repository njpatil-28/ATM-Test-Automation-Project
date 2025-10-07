from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.firefox import GeckoDriverManager
import time

# --- CONFIGURATION ---
# Use the correct Parabank URL
BASE_URL = "https://parabank.parasoft.com/parabank/index.htm"


try:
    # Set up the service object for GeckoDriver using WebDriver Manager
    service = Service(GeckoDriverManager().install())

    # Initialize the Firefox driver
    driver = webdriver.Firefox(service=service)
    print("Firefox browser launched successfully.")

    # Open the application
    driver.get(BASE_URL)
    driver.maximize_window()
    print(f"Navigated to: {BASE_URL}")

    # Optional: Print the page title to confirm navigation
    print(f"Page Title is: {driver.title}")

    # # Wait a few seconds to see the page
    # time.sleep(5)

except Exception as e:
    print(f"An error occurred during setup or execution: {e}")

finally:
    # Always close the browser
    if 'driver' in locals():
        driver.quit()
        print("Browser closed.")