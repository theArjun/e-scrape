from icecream import ic
from selenium.common import TimeoutException
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait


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


# Open in multiple tabs
# https://www.geeksforgeeks.org/python-opening-multiple-tabs-using-selenium/