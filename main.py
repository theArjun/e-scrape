import time

from bizbazar import get_data_from_bizbazar
from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import PRODUCT_NAME_LIST, Site
from sastodeal import get_data_from_sastodeal

if __name__ == '__main__':
    # Getting the url of the website and the product name from the data.py file.
    driver = get_driver()

    product_one = PRODUCT_NAME_LIST[0]
    product_two = PRODUCT_NAME_LIST[1]
    product_three = PRODUCT_NAME_LIST[2]
    product_four = PRODUCT_NAME_LIST[3]
    product_five = PRODUCT_NAME_LIST[4]
    product_six: str = PRODUCT_NAME_LIST[5]

    SITE_MAPPINGS = {
        Site.BIZBAZAR: get_data_from_bizbazar,
        Site.DARAZ: get_data_from_daraz,
        Site.SASTODEAL: get_data_from_sastodeal,
    }

    print(SITE_MAPPINGS.get(Site.SASTODEAL)(driver, product_six))
    time.sleep(20)
