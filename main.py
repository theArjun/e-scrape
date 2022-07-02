import time

from data import PRODUCT_NAME_LIST, ECOMMERCE_SITES

from sastodeal import get_price_from_sastodeal
from daraz import get_price_from_daraz
from bizbazar import get_price_from_bizbazar
from browser_driver import get_driver
from icecream import ic

# Getting the url of the website and the product name from the data.py file.
driver = get_driver()
bizbazar = ECOMMERCE_SITES.get("Bizbazar")
daraz = ECOMMERCE_SITES.get("Daraz")
sastodeal = ECOMMERCE_SITES.get("Sastodeal")
product_one = PRODUCT_NAME_LIST[0]
product_two = PRODUCT_NAME_LIST[1]
product_three = PRODUCT_NAME_LIST[2]
product_four = PRODUCT_NAME_LIST[3]
product_five = PRODUCT_NAME_LIST[4]

get_price_from_bizbazar(driver, bizbazar, product_five)
# ic(get_price_from_daraz(driver, daraz, product_two))
# get_price_from_sastodeal(driver, sastodeal, product_four)


time.sleep(20)

