from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def get_driver():
    """
    This function returns a webdriver object.
    """
    # Create options
    options = webdriver.ChromeOptions()
    # Start maximized
    options.add_argument("--start-maximized")
    # Disable notifications
    options.add_argument("--disable-notifications")
    # Start headless
    # options.add_argument("--headless")
    # Desired Capabilities
    # Create driver
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)
