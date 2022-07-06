import pandas as pd
from icecream import ic

from bizbazar import get_data_from_bizbazar
from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import Site
from products import get_products_list
from sastodeal import get_data_from_sastodeal

if __name__ == '__main__':
    # Getting the url of the website and the product name from the data.py file.
    driver = get_driver()

    SITE_MAPPINGS = {
        Site.BIZBAZAR: get_data_from_bizbazar,
        Site.DARAZ: get_data_from_daraz,
        Site.SASTODEAL: get_data_from_sastodeal,
    }

    products = get_products_list('cscart_product_reviews',
                                 'products/cscart_product_reviews.xlsx')
    daraz_data_list = []
    bizbazar_data_list = []
    sastodeal_data_list = []
    for index, product in enumerate(products):
        # If the index is greater than 2, then break the loop.
        if index > 2:
            break
        print(f'{index + 1}. {product}')
        daraz_data = SITE_MAPPINGS[Site.DARAZ](driver, product)
        # If the product is not found in Daraz, skip that product.
        daraz_data_list.append(daraz_data)
        bizbazar_data = SITE_MAPPINGS[Site.BIZBAZAR](driver, product)
        bizbazar_data_list.append(bizbazar_data)

    # Remove None from daraz_data_list.
    daraz_data_list = [x for x in daraz_data_list if x is not None]
    # Remove None from bizbazar_data_list.
    bizbazar_data_list = [x for x in bizbazar_data_list if x is not None]
    # Convert list of dictionaries to dataframe
    daraz_df = pd.DataFrame(daraz_data_list)
    bizbazar_df = pd.DataFrame(bizbazar_data_list)
    # Save the dataframe to a excel file.
    daraz_df.to_excel('products/daraz.xlsx', index=False)
    bizbazar_df.to_excel('products/bizbazar.xlsx', index=False)

