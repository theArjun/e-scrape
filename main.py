from icecream import ic
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from webdriver_manager.chrome import ChromeDriverManager
from data import PRODUCT_NAME_LIST, ECOMMERCE_SITES

# Create options
options = webdriver.ChromeOptions()
# Start maximized
options.add_argument("--start-maximized")

# Create driver
driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)


def get_price_from_bizbazar(driver, ecommerce_site, product_name):
    """
    > The function takes a webdriver, an ecommerce site, and a product name as arguments and returns the price of the
    product

    :param driver: The webdriver object
    :param ecommerce_site: The URL of the ecommerce site
    :param product_name: The name of the product you want to search for
    :return: The price of the product.
    """
    driver.get(ecommerce_site)
    wait = WebDriverWait(driver, 10)
    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, '//*[@id="search_input"]'))).click()
    # Find element by ID
    input_box = driver.find_element(By.ID, 'search_input')
    input_box.send_keys(product_name)
    input_box.send_keys(Keys.ENTER)
    # Wait until the element appears
    try:
        wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 '//*[@id="products_search_total_found_11"]'))).click()
    except TimeoutException:
        ic("Loading took too much time!")

    # Find element by XPATH
    search_count_el = driver.find_element(By.ID,
                                          'products_search_total_found_11')
    # Display content of search count el
    ic(product_name, search_count_el.text)
    # Fetch the text from the search count el
    search_count = search_count_el.text
    # Get the digit from the search count
    search_count_digit = search_count.split(' ')[-1]
    try:
        # Convert the string to integer
        search_count_digit = int(search_count_digit)
        if search_count_digit > 0:
            ic("Found!")
        else:
            ic("Not found!")
    except ValueError:
        ic("ValueError: search_count_digit is not an integer")
    # Fetch the price from the paginated list.
    price_xpath_starts_with = 'sec_discounted_price_'
    price_span_el = driver.find_element(
        By.XPATH, f'//span[starts-with(@id, "{price_xpath_starts_with}")]')
    ic(price_span_el.text)
    try:
        # Convert price to float
        price = float(price_span_el.text)
        ic(f"Price from Bizbazar: {price}")
        return price
    except ValueError:
        ic("ValueError: price is not a float")
    return None


def get_price_from_daraz(driver, ecommerce_site, product_name):
    """
    > The function takes in a webdriver object, an ecommerce site and a product name as input and returns the price of
    the product

    :param driver: The webdriver object that you created in the previous step
    :param ecommerce_site: The URL of the ecommerce site you want to scrape
    :param product_name: The name of the product you want to search for
    """
    driver.get(ecommerce_site)
    wait = WebDriverWait(driver, 10)
    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, '//*[@id="q"]'))).click()
    # Find element by ID
    input_box = driver.find_element(By.ID, 'q')
    input_box.send_keys(product_name)
    input_box.send_keys(Keys.ENTER)

    # Wait until the element appears
    try:
        grid_item_class = 'gridItem--'
        wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 f'//div[starts-with(@class, "{grid_item_class}")]')))

    except TimeoutException:
        ic("Loading took too much time!")

    # Find element by XPATH
    total_element_displayed_xpath_starts_with = ' tips--'
    total_element_displayed_el = driver.find_element(
        By.XPATH, f'//div[starts-with(@class, "{total_element_displayed_xpath_starts_with}")]')
    tips_text = total_element_displayed_el.text

    # Get total search count
    search_count = [int(word) for word in tips_text.split() if word.isdigit()][0]
    ic(f"Search count: {search_count}")

    grid_box_el = driver.find_element(By.XPATH,
                                      '//div[starts-with(@class, "gridItem--")]')
    # Notice that a dot is prepended to the XPATH string for relative Xpath.
    first_box = grid_box_el.find_element(By.XPATH, './/div[starts-with(@class, "box--")]')
    price_span_el = first_box.find_element(By.XPATH, './/span[starts-with(@class, "currency--")]')
    try:
        # Convert price to float
        price = [int(word) for word in price_span_el.text.split() if word.isdigit()]
        ic(f"Price from Daraz: {price}")
        return price
    except ValueError:
        ic("ValueError: price is not a float")
    return None


# Getting the url of the website and the product name from the data.py file.
bizbazar = ECOMMERCE_SITES.get("Bizbazar")
daraz = ECOMMERCE_SITES.get("Daraz")
product_name = PRODUCT_NAME_LIST[0]

get_price_from_bizbazar(driver, bizbazar, product_name)
get_price_from_daraz(driver, daraz, product_name)

time.sleep(5)
driver.quit()
