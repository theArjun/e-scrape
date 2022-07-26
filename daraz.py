import warnings
from dataclasses import asdict
from datetime import datetime

from icecream import ic
from selenium.common import TimeoutException, WebDriverException, NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from constants import TIMEOUT_WAIT
from data import ECOMMERCE_SITES
from interface import ProductData

daraz = ECOMMERCE_SITES.get("Daraz")


def get_data_from_daraz(driver, product_name, ecommerce_site=daraz):
    """
    > The function takes in a webdriver object, an ecommerce site and a product
    name as input and returns the price of the product

    :param driver: The webdriver object that you created in the previous step
    :param ecommerce_site: The URL of the ecommerce site you want to scrape
    :param product_name: The name of the product you want to search for
    """
    url_param = product_name.replace(' ', '+')
    search_url = ecommerce_site.format(url_param)
    try:
        driver.get(search_url)
    except WebDriverException:
        return None
    wait = WebDriverWait(driver, TIMEOUT_WAIT)

    # Wait until the element appears
    try:
        grid_item_class = 'gridItem--'
        wait.until(
            EC.element_to_be_clickable(
                (By.XPATH,
                 f'//div[starts-with(@class, "{grid_item_class}")]')))
    except TimeoutException:
        ic("Loading took too much time!")
    except WebDriverException:
        ic("WebDriverException: Loading took too much time!")

    # Find element by XPATH
    try:
        total_element_displayed_xpath_starts_with = ' tips--'
        total_element_displayed_el = driver.find_element(
            By.XPATH,
            f'//div[starts-with(@class, "{total_element_displayed_xpath_starts_with}")]')
        tips_text = total_element_displayed_el.text

        # Get total search count
        search_count = [int(word) for word in tips_text.split() if word.isdigit()][
            0]
        ic(f"Search count: {search_count}")

        if search_count == 0:
            return 'N/A'
    except NoSuchElementException:
        return 'N/A'  

    grid_box_el = driver.find_element(By.XPATH,
                                      '//div[starts-with(@class, "gridItem--")]')
    # Notice that a dot is prepended to the XPATH string for relative Xpath.
    first_box = grid_box_el.find_element(By.XPATH,
                                         './/div[starts-with(@class, "box--")]')
    return get_price_from_paginated_list(first_box)

def get_price_from_paginated_list(first_box):
    price_span_el = first_box.find_element(By.XPATH,
                                           './/span[starts-with(@class, "currency--")]')
    price = None
    try:
        price = price_span_el.text.split()
        ic(f"Price from Daraz: {price}")
    except ValueError:
        warnings.warn("ValueError: price is not a float", source='daraz.py')
    return price






