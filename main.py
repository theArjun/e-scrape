import pandas as pd

from browser_driver import get_driver
from daraz import get_data_from_daraz
from data import Site
from products import get_products_list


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
        Site.DARAZ: get_data_from_daraz,
    }

    products = get_products_list('list', 'products/list.xlsx')
    daraz_data_list = []
    for index, product in enumerate(products):
        # If the index is greater than 1000, then break the loop.
        if index > 1000:
            break
        print(f'{index + 1}. {product}')
        daraz_data = SITE_MAPPINGS[Site.DARAZ](driver, product)
        daraz_data_list.append(daraz_data)

    save_to_excel(daraz_data_list, 'products/daraz.xlsx', 'Daraz')

    driver.quit()
