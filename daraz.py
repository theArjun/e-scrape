import warnings
from dataclasses import asdict
from datetime import datetime

from icecream import ic
from selenium.common import TimeoutException, WebDriverException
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
    ic(search_url)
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
        return None

    grid_box_el = driver.find_element(By.XPATH,
                                      '//div[starts-with(@class, "gridItem--")]')
    # Notice that a dot is prepended to the XPATH string for relative Xpath.
    first_box = grid_box_el.find_element(By.XPATH,
                                         './/div[starts-with(@class, "box--")]')
    price = get_price_from_paginated_list(first_box)

    # Fetch the anchor tag from the first box
    anchor_tag_el = first_box.find_element(By.XPATH, './/a')
    # Get the href attribute of the anchor tag
    href_attribute = anchor_tag_el.get_attribute('href')
    ic(f"Href attribute: {href_attribute}")
    try:
        driver.get(href_attribute)
        seller_name = get_seller_name(driver, wait)
        # Simluate mouse scrolling
        driver.execute_script("window.scrollTo(0, 1000);")
        average_rating = get_average_rating(driver, wait)
        number_of_reviews = get_number_of_reviews(driver, wait)
        product_data = ProductData(
            name=product_name,
            price=price,
            vendor_name=seller_name,
            ratings=average_rating,
            reviews_count=number_of_reviews,
            search_count=search_count,
            accessed_timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            accessed_url=href_attribute
        )
    except WebDriverException:
        product_data = ProductData(
            name=product_name,
            price=price,
        )

    return asdict(product_data)


def get_price_from_paginated_list(first_box):
    price_span_el = first_box.find_element(By.XPATH,
                                           './/span[starts-with(@class, "currency--")]')
    price = None
    try:
        # Convert price to float
        price = price_span_el.text.split()
        ic(f"Price from Daraz: {price}")
    except ValueError:
        warnings.warn("ValueError: price is not a float", source='daraz.py')
    return price


def get_seller_name(driver, wait):
    # Vendor name
    # Wait until the element appears
    seller_name = None
    try:
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, '//div[starts-with(@class, "seller-name__detail")]')))

        # Find element by XPATH
        seller_name_el = driver.find_element(By.XPATH,
                                             '//div[starts-with(@class, "seller-name__detail")]')
        seller_name = seller_name_el.text
        ic(f"Seller name: {seller_name}")
    except TimeoutException:
        warnings.warn("TimeoutException: seller_name_el is not found",
                      source='daraz.py')
    return seller_name


def get_average_rating(driver, wait):
    # Average rating
    # Wait until the element appears
    average_rating = None
    try:
        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, '//div[starts-with(@class, "score")]')))
        # Find element by XPATH
        average_rating_el = driver.find_element(By.XPATH,
                                                '//div[starts-with(@class, "score")]')
        average_rating = average_rating_el.text
        ic(f"Average rating: {average_rating}")
    except TimeoutException:
        warnings.warn("Average rating loading took too much time!",
                      source="daraz.py")
    return average_rating


def get_number_of_reviews(driver, wait):
    # Number of reviews
    # Wait until the element appears
    number_of_reviews = None
    try:
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, '//div[starts-with(@class, "count")]')))

        # Find element by XPATH
        number_of_reviews_el = driver.find_element(By.XPATH,
                                                   '//div[starts-with(@class, "count")]')
        number_of_reviews = number_of_reviews_el.text
        ic(f"Number of reviews: {number_of_reviews}")
    except TimeoutException:
        warnings.warn("Number of reviews Loading took too much time!",
                      source='daraz.py')
    return number_of_reviews
