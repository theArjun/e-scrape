import warnings
from dataclasses import asdict

from icecream import ic
from selenium.common import TimeoutException, WebDriverException
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from constants import TIMEOUT_WAIT
from data import ECOMMERCE_SITES
from interface import ProductData
from utils import get_digits

bizbazar = ECOMMERCE_SITES.get("Bizbazar")


def get_data_from_bizbazar(driver, product_name, ecommerce_site=bizbazar):
    """
    > The function takes a webdriver, an ecommerce site, and a product name as
    arguments and returns the price of the product.

    :param driver: The webdriver object
    :param ecommerce_site: The URL of the ecommerce site
    :param product_name: The name of the product you want to search for
    :return: The price of the product.
    """
    # The product name contains spaces.
    # Replace the spaces with '+' sign.
    product_data = ProductData(name=product_name)
    url_param = product_name.replace(' ', '+')
    search_url = ecommerce_site.format(url_param)
    try:
        driver.get(search_url)
    except WebDriverException:
        return asdict(product_data)
    wait = WebDriverWait(driver, TIMEOUT_WAIT)
    try:
        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH,
                 '//*[@id="products_search_total_found_11"]')))
    except TimeoutException:
        warnings.warn("Loading took too much time!")
        return asdict(product_data)

    search_count = get_search_counts(driver, product_name)

    # If the search count is more than or equal to 1,
    # then click the product link.
    if search_count >= 1:
        # Find the first box.
        first_box_el = driver.find_element(By.XPATH,
                                           '//*[@data-ut2-load-more="first-item"]')
        # Fetch the anchor tag from the first box.
        anchor_tag_el = first_box_el.find_element(By.TAG_NAME, 'a')
        product_data.reviews_count = get_product_reviews_count(driver,
                                                               first_box_el)
        # Get the href of the anchor tag.
        product_data.accessed_url = anchor_tag_el.get_attribute('href')
        # Navigate to the href.
        try:
            driver.get(product_data.accessed_url)
        except WebDriverException:
            return asdict(product_data)
        # Wait for the price to load.
        price_xpath_starts_with = 'sec_discounted_price_'
        wait.until(EC.visibility_of_element_located(
            (By.XPATH, f'//*[starts-with(@id, "{price_xpath_starts_with}")]')))

        product_data.price = get_price_from_paginated_list(driver)
        product_data.vendor_name = get_vendor_name(driver)
        product_data.ratings = get_product_ratings(driver)
        return asdict(product_data)


def get_vendor_name(driver):
    # Fetch the vendor name
    vendor_name_el = driver.find_element(By.XPATH,
                                         '//*[@class="ut2-vendor-block__name"]')
    anchor_tag_vendor_name_el = vendor_name_el.find_element(By.TAG_NAME, 'a')
    vendor_name = anchor_tag_vendor_name_el.text
    ic(f"Vendor name: {vendor_name}")
    return vendor_name


def get_product_ratings(driver):
    """
    It finds the average rating of the product by finding the element with the id
    that starts with "product_review_product_rating_overview_short"

    :param driver: The Selenium webdriver object
    :return: The average rating of the product.
    """
    # Fetch the average ratings
    try:
        rating_xpath = 'ty-product-review-product-rating-overview__rating'
        driver.find_element(By.ID, "product_reviews").click()
        average_rating_el = driver.find_element(By.XPATH,
                                                f'//*[@class="{rating_xpath}"]')
        average_rating = average_rating_el.text
        ic(f"Average rating: {average_rating}")
    except NoSuchElementException:
        average_rating = "Not available"
    return average_rating


def get_product_reviews_count(driver, first_box):
    """
    It fetches the reviews count from the first box

    :param driver: The webdriver object
    :param first_box: The first box in the search results
    :return: The number of reviews for the product.
    """
    try:
        # Fetch the reviews count from the first box.
        reviews_count_el = first_box.find_element(By.XPATH,
                                                  '//*[@class="cn-reviews"]')
        reviews_count = reviews_count_el.text
        ic(f"Reviews count: {reviews_count}")
        return reviews_count
    except NoSuchElementException:
        return 0


def get_search_counts(driver, product_name):
    """
    > The function takes in a Selenium driver and a product name, searches for
    the product name, and returns the number of search results.

    :param driver: the webdriver object
    :param product_name: The name of the product you want to search for
    :return: The number of search results for the product name.
    """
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
        return int(search_count_digit)
    except ValueError:
        warnings.warn("ValueError: search_count_digit is not an integer")
        return None


def get_price_from_paginated_list(driver):
    """
    > Fetch the price from the paginated list

    :param driver: The Selenium webdriver object
    :return: The price of the item.
    """
    # Fetch the price from the paginated list.
    price_xpath_starts_with = 'sec_discounted_price_'
    price_span_el = driver.find_element(
        By.XPATH, f'//span[starts-with(@id, "{price_xpath_starts_with}")]')
    try:
        # Convert price to float
        price_text = price_span_el.text
        before_decimal = price_text.split('.')[
            0] if '.' in price_text else price_text
        price = get_digits(before_decimal)
        ic(f'Price: {price}')
        return price
    except ValueError:
        warnings.warn("ValueError: price_span_el.text is not a float",
                      source="bizbazar.py")
        return None

# Open in multiple tabs
# https://www.geeksforgeeks.org/python-opening-multiple-tabs-using-selenium/
