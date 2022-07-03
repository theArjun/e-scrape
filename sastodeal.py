from icecream import ic
from selenium.common import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from constants import TIMEOUT_WAIT
from data import ECOMMERCE_SITES

sastodeal = ECOMMERCE_SITES.get("Sastodeal")


def get_data_from_sastodeal(driver, product_name, ecommerce_site=sastodeal):
    """
    This function takes in a webdriver, an ecommerce site, and a product name,
    and returns the price of the product on the ecommerce site.

    :param driver: the webdriver object
    :param ecommerce_site: The name of the ecommerce site you want to scrape
    :param product_name: The name of the product you want to search for
    """

    # The product name contains spaces.
    # Replace the spaces with '+' sign.
    url_param = product_name.replace(' ', '+')
    search_url = ecommerce_site.format(url_param)

    ic(f"Search URL: {search_url}")

    driver.get(search_url)

    search_result_class_name = 'search results'
    try:
        wait = WebDriverWait(driver, TIMEOUT_WAIT)
        wait.until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, search_result_class_name)))
        # Find element by class name
        search_result_el = driver.find_element(By.CLASS_NAME,
                                               search_result_class_name)
        ic(search_result_el.text)
    except NoSuchElementException:
        message_class_name = 'message notice'
        try:
            wait = WebDriverWait(driver, TIMEOUT_WAIT)
            wait.until(
                EC.visibility_of_element_located(
                    (By.CLASS_NAME, message_class_name)))
            # Find element by class name
            message_el = driver.find_element(By.CLASS_NAME,
                                             message_class_name)
            ic(message_el.text)
        except NoSuchElementException:
            ic("No results found")
            return None
        ic("NoSuchElementException: search_result_el is not found")
    except TimeoutException:
        ic("TimeoutException: search_result_el is not found")
        return None
