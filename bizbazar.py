from icecream import ic
from selenium.common import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import warnings


def get_price_from_bizbazar(driver, ecommerce_site, product_name):
    """
    > The function takes a webdriver, an ecommerce site, and a product name as arguments and returns the price of the
    product

    :param driver: The webdriver object
    :param ecommerce_site: The URL of the ecommerce site
    :param product_name: The name of the product you want to search for
    :return: The price of the product.
    """
    # The product name contains spaces.
    # Replace the spaces with '+' sign.
    url_param = product_name.replace(' ', '+')
    search_url = ecommerce_site.format(url_param)
    driver.get(search_url)
    wait = WebDriverWait(driver, 10)
    try:
        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH,
                 '//*[@id="products_search_total_found_11"]')))
    except TimeoutException:
        warnings.warn("Loading took too much time!")

    search_count = get_search_counts(driver, product_name)

    # If the search count is more than or equal to 1, then click the product link.
    if search_count >= 1:
        # Find the first box.
        first_box_el = driver.find_element(By.XPATH, '//*[@data-ut2-load-more="first-item"]')
        # Fetch the anchor tag from the first box.
        anchor_tag_el = first_box_el.find_element(By.TAG_NAME, 'a')
        # Click the anchor tag.
        anchor_tag_el.click()
        # Wait for the price to load.

        price_xpath_starts_with = 'sec_discounted_price_'
        wait.until(
            EC.visibility_of_element_located(
                (By.XPATH,
                    '//*[starts-with(@id, "{}")]'.format(price_xpath_starts_with))))
        price = get_price_from_paginated_list(driver)

        # Fetch the vendor name
        vendor_name_el = driver.find_element(By.XPATH, '//*[@class="ut2-vendor-block__name"]')
        anchor_tag_vendor_name_el = vendor_name_el.find_element(By.TAG_NAME, 'a')
        vendor_name = anchor_tag_vendor_name_el.text
        ic(f"Vendor name: {vendor_name}")







def get_search_counts(driver, product_name):
    """
    > The function takes in a Selenium driver and a product name, searches for the product name, and returns the number of
    search results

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
    ic(price_span_el.text)
    try:
        # Convert price to float
        price = float(price_span_el.text)
        ic(f"Price from Bizbazar: {price}")
        return price
    except ValueError:
        warnings.warn("ValueError: price_span_el.text is not a float", source="bizbazar.py")
    return None

# Open in multiple tabs
# https://www.geeksforgeeks.org/python-opening-multiple-tabs-using-selenium/
