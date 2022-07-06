import pandas as pd

from bizbazar import get_data_from_bizbazar
from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import Site
from products import get_products_list
from sastodeal import get_data_from_sastodeal


def save_to_excel(data_list, excel_file_name, sheet_name):
    # Remove None from data_list.
    data_list = [x for x in data_list if x is not None]
    # Convert list of dictionaries to dataframe
    df = pd.DataFrame(data_list)
    # Save the dataframe to a excel file.
    df.to_excel(excel_file_name, sheet_name=sheet_name, index=False)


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
        # daraz_data = SITE_MAPPINGS[Site.DARAZ](driver, product)
        # daraz_data_list.append(daraz_data)
        # bizbazar_data = SITE_MAPPINGS[Site.BIZBAZAR](driver, product)
        # bizbazar_data_list.append(bizbazar_data)
        sastodeal_data = SITE_MAPPINGS[Site.SASTODEAL](driver, product)
        sastodeal_data_list.append(sastodeal_data)

    # save_to_excel(daraz_data_list, 'products/daraz.xlsx', 'Daraz')
    # save_to_excel(bizbazar_data_list, 'products/bizbazar.xlsx', 'Bizbazar')
    save_to_excel(sastodeal_data_list, 'products/sastodeal.xlsx', 'Sastodeal')

    driver.quit()
