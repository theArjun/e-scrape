import pandas as pd


def get_products_list(sheet_name, file_name):
    # Load a excel file
    xl = pd.ExcelFile(file_name)
    # Fetch the sheet 'cscart_product_reviews'
    df = xl.parse(sheet_name)
    # Iterate over the product name and is_done column
    products = []
    for index, row in df.iterrows():
        # Parse integer from is_done column
        try:
            is_done = int(row.get('is_done', 0))
        except ValueError:
            continue
        # If the product is not read, then mark it as read
        if is_done == 0:
            products.append(row['Product'])
            pass
        else:
            continue
    return products
