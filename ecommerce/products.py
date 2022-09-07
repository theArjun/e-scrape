import pandas as pd


def get_products():
    product_data = pd.read_excel(
        'data/products.xlsx',
        sheet_name='Default',
    )
    for index, row in product_data.iterrows():

        # For now, don't crawl more than 4 products.
        if index == 1:
            break

        is_done = row['Done']
        if is_done == 1:
            continue
        yield index, row


def get_url_param(name):
    return name.replace(' ', '+')


__all__ = [
    'get_url_param',
    'get_products',
]
