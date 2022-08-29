import random
import sys
import time

import pandas as pd

from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import Site

if __name__ == '__main__':
    driver = get_driver()
    # Read from Excel file.
    product_data = pd.read_excel(
        'data/shrawan.xlsx',
        sheet_name='Default',
    )
    # Getting the url of the website and the product name from
    # the data.py file.
    SITE_MAPPINGS = {
        Site.DARAZ: get_data_from_daraz,
    }
    try:
        # Iterate over the products.
        for index, row in product_data.iterrows():
            product = row['Product']
            try:
                bizbazar_price = float(row['Bizbazar'])
            except ValueError:
                bizbazar_price = None
            done = row['Done']
            if done == 1:
                continue
            daraz_price = SITE_MAPPINGS[Site.DARAZ](driver, product)
            try:
                daraz_price = float(daraz_price[1])
            except (ValueError, IndexError):
                daraz_price = None
            if not bizbazar_price or daraz_price in {None, 0} or isinstance(
                    daraz_price, str):
                difference = 'N/A'
            else:
                difference = bizbazar_price - daraz_price
            product_data.at[index, 'Done'] = 1
            product_data.at[index, 'Daraz'] = daraz_price
            product_data.at[index, 'Difference'] = difference
            # Dont save index to excel file.
            product_data.to_excel(
                'data/shrawan.xlsx',
                sheet_name='Default',
                index=False,
            )
            sleep_interval = random.uniform(0.05, 10.0)
            print(f'Sleeping for {sleep_interval} seconds')
            time.sleep(sleep_interval)
        driver.quit()
    except KeyboardInterrupt:
        product_data.to_excel(
            'data/shrawan.xlsx',
            sheet_name='Default',
            index=False,
        )
        driver.quit()
        sys.exit(0)
