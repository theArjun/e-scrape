import warnings

from icecream import ic
from selenium.common import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.webdriver import ChromiumDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as condition
from selenium.webdriver.support.wait import WebDriverWait

from utils.constants import TIMEOUT_WAIT
from utils.data import ECOMMERCE_SITES


daraz = ECOMMERCE_SITES.get('Daraz')


def get_data_from_daraz(driver: ChromiumDriver,
                        product_name: str,
                        ecommerce_site: str = daraz):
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
        # headers = {
        #     'User-Agent':
        #         'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1)'
        # }
        # response = requests.get(search_url, headers=headers)

        # Open a new tab in the browser and navigate to the search URL
        driver.execute_script(f'window.open("{search_url}", "_blank");')
        driver.switch_to.window(driver.window_handles[-1])
    except WebDriverException:
        return None
    wait = WebDriverWait(driver, TIMEOUT_WAIT)
    # Wait until the element appears
    try:
        grid_item_class = 'gridItem--'
        wait.until(
            condition.element_to_be_clickable(
                (By.XPATH,
                 f'//div[starts-with(@class, "{grid_item_class}")]')))
    except TimeoutException:
        ic('Loading took too much time!')
        close_tab(driver)
    except WebDriverException:
        ic("WebDriverException: Loading took too much time!")
        close_tab(driver)

    # Find element by XPATH
    try:
        total_element_displayed_xpath_starts_with = ' tips--'
        total_element_displayed_el = driver.find_element(
            By.XPATH,
            f'//div[starts-with(@class, '
            f'"{total_element_displayed_xpath_starts_with}")]'
        )
        tips_text = total_element_displayed_el.text

        # Get total search count
        search_count = [int(w) for w in tips_text.split() if w.isdigit()][0]
        ic(f'Search count: {search_count}')

        if search_count == 0:
            return 'N/A'
    except NoSuchElementException:
        return 'N/A'

    grid_box_el = driver.find_element(
        By.XPATH,
        '//div[starts-with(@class, "gridItem--")]',
    )
    # Notice that a dot is prepended to the XPATH string for relative Xpath.
    first_box = grid_box_el.find_element(
        By.XPATH,
        './/div[starts-with(@class, "box--")]',
    )
    price = get_price_from_paginated_list(first_box)
    # Close the tab after getting the price
    close_tab(driver)
    return price


def close_tab(driver):
    """
    It closes the current tab and switches back to the first tab

    :param driver: the webdriver object
    """
    driver.execute_script('window.close();')
    driver.switch_to.window(driver.window_handles[0])


def get_price_from_paginated_list(first_box):
    """
    It takes a WebElement object as an argument, and returns a list of strings

    :param first_box: the first box in the paginated list of products
    :return: Price in float
    """
    price_span_el = first_box.find_element(
        By.XPATH,
        './/span[starts-with(@class, "currency--")]',
    )
    price = None
    try:
        price = price_span_el.text.split()
        ic(f'Price from Daraz: {price}')
    except ValueError:
        warnings.warn('ValueError: price is not a float', source='daraz.py')
    return price
