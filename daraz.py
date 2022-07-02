from icecream import ic
from selenium.common import TimeoutException
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait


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
        price = price_span_el.text.split()
        ic(f"Price from Daraz: {price}")
        return price
    except ValueError:
        ic("ValueError: price is not a float")
    return None
