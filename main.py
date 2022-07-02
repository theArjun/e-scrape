import time

from bizbazar import get_price_from_bizbazar
from browser_driver import get_driver
from daraz import get_price_from_daraz
from data import PRODUCT_NAME_LIST
from sastodeal import get_price_from_sastodeal

if __name__ == '__main__':
    # Getting the url of the website and the product name from the data.py file.
    driver = get_driver()

    product_one = PRODUCT_NAME_LIST[0]
    product_two = PRODUCT_NAME_LIST[1]
    product_three = PRODUCT_NAME_LIST[2]
    product_four = PRODUCT_NAME_LIST[3]
    product_five = PRODUCT_NAME_LIST[4]
    product_six = PRODUCT_NAME_LIST[5]

    SITE_MAPPINGS = {
        "Bizbazar": get_price_from_bizbazar,
        "Daraz": get_price_from_daraz,
        "Sastodeal": get_price_from_sastodeal,
    }

    print(SITE_MAPPINGS.get("Daraz")(driver, product_six))
    time.sleep(20)
