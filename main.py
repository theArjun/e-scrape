import pandas as pd

from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import Site
from icecream import ic
import os, sys


if __name__ == '__main__':
    try:
        # Getting the url of the website and the product name from the data.py file.
        driver = get_driver()

        SITE_MAPPINGS = {
            Site.DARAZ: get_data_from_daraz,
        }

        # Read from the excel file.
        product_data = pd.read_excel('data/shrawan.xlsx', sheet_name='Default')
        # Iterate over the products.
        for index, row in product_data.iterrows():
            product = row['Product']
            done = row['Done']
            if done == 1:
                continue
            daraz_price = SITE_MAPPINGS[Site.DARAZ](driver, product)
            daraz_price = 'N/A' if daraz_price is None else daraz_price[1]
            # Update the excel file.
            # Update the Done column.
            product_data.at[index, 'Done'] = 1
            # Update the Daraz price column.
            product_data.at[index, 'Daraz'] = daraz_price
        product_data.to_excel('data/shrawan.xlsx', sheet_name='Default')
        driver.quit()
    except KeyboardInterrupt:
        product_data.to_excel('data/shrawan.xlsx', sheet_name='Default')
        driver.quit()
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
